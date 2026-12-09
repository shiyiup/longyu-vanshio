/* 全站统一页头：大类菜单（窄屏从右侧折叠）、分享、明暗切换、回到顶部。
   依赖 js/config.js 提供的 window.__CATS__。 */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const CATS = window.__CATS__ || [];

  /* ---------- 1. 大类菜单 ---------- */
  const nav = $('#headNav');
  if (nav) {
    const list = $('#headNavList', nav);
    const moreWrap = $('.head-nav-more-wrap', nav);
    const moreBtn = $('#headNavMore', nav);
    const dropdown = $('#headNavDropdown', nav);
    const curFile = (location.pathname.split('/').pop() || 'index.html') || 'index.html';

    list.innerHTML = CATS.map(c =>
      `<a class="head-nav-item${c.href === curFile ? ' on' : ''}" href="${c.href}" title="${c.zh}">${c.zh}</a>`
    ).join('');

    function layout() {
      const items = $$('.head-nav-item', list);
      items.forEach(el => { el.style.display = ''; });
      moreWrap.hidden = true;
      dropdown.hidden = true;
      dropdown.innerHTML = '';
      moreBtn.setAttribute('aria-expanded', 'false');
      moreBtn.classList.remove('on');

      // 菜单绝对居中：可用宽度 = 页头宽 - 左(brand) - 右(tools) - 两侧留白
      const head = nav.parentElement;
      const brand = $('.brand', head);
      const tools = $('#headTools', head);
      const hStyle = getComputedStyle(head);
      const padX = parseFloat(hStyle.paddingLeft) + parseFloat(hStyle.paddingRight);
      const brandW = brand ? brand.getBoundingClientRect().width : 0;
      const toolsW = tools ? tools.getBoundingClientRect().width : 0;
      // 两侧各留 12px 呼吸位，避免菜单贴住品牌/工具
      const avail = Math.max(36, head.clientWidth - padX - brandW - toolsW - 24);
      nav.style.maxWidth = avail + 'px';

      // 关键：nav 为 width:max-content，clientWidth 是内容宽而非可用宽，必须用 avail 判断
      if (list.getBoundingClientRect().width <= avail - 2) return;

      moreWrap.hidden = false;
      const limit = avail - moreWrap.getBoundingClientRect().width - 4;
      const hidden = [];
      for (let i = items.length - 1; i >= 0; i--) {
        items[i].style.display = 'none';
        hidden.unshift(items[i]);
        if (list.getBoundingClientRect().width <= limit) break;
      }
      if (!hidden.length) { moreWrap.hidden = true; return; }
      dropdown.innerHTML = hidden.map(el =>
        `<a class="head-nav-item${el.classList.contains('on') ? ' on' : ''}" href="${el.href}">${el.textContent}</a>`
      ).join('');
    }

    layout();
    window.addEventListener('resize', layout);
    window.addEventListener('load', layout);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

    moreBtn.addEventListener('click', e => {
      e.stopPropagation();
      const open = dropdown.hidden;
      dropdown.hidden = !open;
      moreBtn.setAttribute('aria-expanded', String(open));
      moreBtn.classList.toggle('on', open);
    });
    document.addEventListener('click', e => {
      if (!nav.contains(e.target)) {
        dropdown.hidden = true;
        moreBtn.setAttribute('aria-expanded', 'false');
        moreBtn.classList.remove('on');
      }
    });
  }

  /* ---------- 1.2 窄屏汉堡菜单 ---------- */
  const menuBtn = $('#menuBtn');
  const menuPanel = $('#menuPanel');
  function closeMenu() {
    if (!menuPanel) return;
    menuPanel.hidden = true;
    if (menuBtn) menuBtn.setAttribute('aria-expanded', 'false');
  }
  if (menuBtn && menuPanel) {
    const curFile = (location.pathname.split('/').pop() || 'index.html') || 'index.html';
    menuPanel.innerHTML = CATS.map(c =>
      `<a class="mi${c.href === curFile ? ' on' : ''}" href="${c.href}" style="--tint:${c.tint || ''}">` +
      `<span class="mi-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${c.icon || ''}</svg></span>` +
      `<span class="mi-txt"><b>${c.zh}</b><small>${c.en || ''}</small></span></a>`
    ).join('');
    menuBtn.addEventListener('click', e => {
      e.stopPropagation();
      const open = menuPanel.hidden;
      menuPanel.hidden = !open;
      menuBtn.setAttribute('aria-expanded', String(open));
      if (open) {
        // 搜索若展开则收起，二者互斥
        if (searchBox && searchBox.classList.contains('open') && typeof window.__closeSearch === 'function') window.__closeSearch();
        document.addEventListener('keydown', onKey);
      } else {
        document.removeEventListener('keydown', onKey);
      }
    });
    function onKey(ev) { if (ev.key === 'Escape') { closeMenu(); menuBtn.focus(); document.removeEventListener('keydown', onKey); } }
    menuPanel.addEventListener('click', e => { if (e.target.closest('.mi')) closeMenu(); });
    document.addEventListener('click', e => {
      if (!e.target.closest('#headMenu')) closeMenu();
    });
    window.__closeMenu = closeMenu;
  }

  /* ---------- 1.5 可展开搜索 + 首页全站建议 ---------- */
  const searchBox = $('#headSearch');
  const searchBtn = $('#searchBtn');
  const q = $('#q');
  const clearBtn = $('#searchClear');
  if (searchBox && searchBtn && q) {
    let suggest = null;

    function setOpen(on) {
      searchBox.classList.toggle('open', on);
      document.querySelector('.site-head').classList.toggle('searching', on);
      searchBtn.setAttribute('aria-expanded', String(on));
      if (on && typeof window.__closeMenu === 'function') window.__closeMenu();
      if (on) {
        q.removeAttribute('tabindex');
        q.focus();
      } else {
        q.setAttribute('tabindex', '-1');
        q.blur();
        q.value = '';
        searchBox.classList.remove('has-text');
        hideSuggest();
        q.dispatchEvent(new Event('input', { bubbles: true })); // 恢复类目页全部卡片
      }
      // 工具区宽度变化后重算菜单折叠，避免与搜索框重叠
      window.dispatchEvent(new Event('resize'));
    }
    function syncText() {
      searchBox.classList.toggle('has-text', !!q.value.trim());
    }
    function hideSuggest() { if (suggest) { suggest.remove(); suggest = null; } }

    searchBtn.addEventListener('click', e => {
      e.stopPropagation();
      setOpen(!searchBox.classList.contains('open'));
    });
    q.addEventListener('input', () => {
      syncText();
      if (document.body.classList.contains('home-page')) renderHomeSuggest(q.value.trim());
    });
    if (clearBtn) clearBtn.addEventListener('click', () => {
      q.value = ''; syncText(); q.focus();
      if (document.body.classList.contains('home-page')) hideSuggest();
      // 类目页：清空即触发 input 事件恢复全部卡片
      q.dispatchEvent(new Event('input', { bubbles: true }));
    });
    document.addEventListener('click', e => {
      if (searchBox.contains(e.target) || (suggest && suggest.contains(e.target))) return;
      if (q.value.trim()) return; // 有关键词时保持展开状态
      setOpen(false);
    });
    document.addEventListener('keydown', e => {
      if (e.key === '/' && document.activeElement !== q &&
          !/^(INPUT|TEXTAREA)$/.test((document.activeElement || {}).tagName || '')) {
        e.preventDefault();
        setOpen(true);
      }
      if (e.key === 'Escape' && searchBox.classList.contains('open')) {
        if (document.activeElement === q) { e.stopPropagation(); setOpen(false); }
      }
    });

    /* 首页：跨九大类 + 所有词条的全站搜索建议 */
    function buildIndex() {
      const idx = [];
      const CATS = window.__CATS__ || [];
      CATS.forEach(c => idx.push({
        kind: '大类', name: c.zh + (c.en ? ' · ' + c.en : ''), from: '分类入口',
        href: c.href, ix: (c.zh + ' ' + (c.en || '') + ' ' + (c.summary || '') + ' ' + (c.detail || '')).toLowerCase()
      }));
      const VL = window.__VL__;
      if (VL) {
        (VL.styles || []).forEach(s => idx.push({
          kind: '风格', name: s.name || s.ref, from: '手绘风格',
          href: 'handdraw.html#' + s.id, ix: [s.id, s.name, s.ref, s.nameEn,
            ...Object.values(s.tags || {}).flat()].join(' ').toLowerCase()
        }));
        (VL.layouts || []).forEach(x => idx.push({
          kind: '图型', name: x.name, from: '手绘风格',
          href: 'handdraw.html#' + x.id, ix: [x.id, x.name, x.nameEn, ...(x.keywords || [])].join(' ').toLowerCase()
        }));
        (VL.colors || []).forEach(x => idx.push({
          kind: '色彩', name: x.nameZh, from: '手绘风格',
          href: 'handdraw.html#' + x.id, ix: [x.id, x.nameZh, x.nameEn, x.hex].join(' ').toLowerCase()
        }));
        (VL.tones || []).forEach(x => idx.push({
          kind: '影调', name: x.nameZh, from: '手绘风格',
          href: 'handdraw.html#' + x.id, ix: [x.id, x.nameZh, x.nameEn].join(' ').toLowerCase()
        }));
      }
      const LARK = window.__LARK__;
      if (LARK && LARK.cats) {
        Object.keys(LARK.cats).forEach(cid => {
          const c = LARK.cats[cid];
          const file = (CATS.find(x => (x.id || x.href.replace('.html', '')) === cid) || {}).href || cid + '.html';
          (c.items || []).forEach(x => idx.push({
            kind: c.zh.replace(/风格|技法|语言|增强|色彩$/g, '') || '词条',
            name: x.name, from: c.zh,
            href: file + '#' + x.id,
            ix: [x.id, x.name, x.nameEn, x.group, x.full, x.sample].join(' ').toLowerCase()
          }));
        });
      }
      return idx;
    }
    let index = null;
    function renderHomeSuggest(kw) {
      hideSuggest();
      if (!kw) return;
      if (!index) index = buildIndex();
      const terms = kw.toLowerCase().split(/\s+/).filter(Boolean);
      const hits = index.filter(it => terms.every(t => it.ix.includes(t))).slice(0, 30);
      suggest = document.createElement('div');
      suggest.className = 'search-suggest';
      const groups = {};
      hits.forEach(h => { (groups[h.kind] || (groups[h.kind] = [])).push(h); });
      const kinds = Object.keys(groups);
      suggest.innerHTML = kinds.length ? kinds.map(k =>
        `<div class="ss-group">${k} · ${groups[k].length}</div>` + groups[k].map((h, i) =>
          `<button class="ss-item" data-href="${h.href.replace(/"/g, '&quot;')}">` +
          `<span class="ss-kind">${k}</span><span class="ss-name">${h.name.replace(/</g, '&lt;')}</span>` +
          `<span class="ss-from">${h.from}</span></button>`).join('')
      ).join('') : '<div class="ss-empty">没有匹配的内容，换个词试试</div>';
      document.body.appendChild(suggest);
      const r = searchBox.getBoundingClientRect();
      suggest.style.top = (r.bottom + 8) + 'px';
      suggest.style.right = Math.max(12, window.innerWidth - r.right) + 'px';
      suggest.addEventListener('click', e => {
        const item = e.target.closest('.ss-item');
        if (!item) return;
        location.href = item.dataset.href;
      });
    }
    window.__closeSearch = () => setOpen(false);
  }

  /* ---------- 2. Toast ---------- */
  let toastEl, toastTimer;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'vt-toast';
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2200);
  }
  window.__VANSHIO_TOAST__ = toast;

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(() => true, () => fallbackCopy(text));
    }
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;left:0;top:0;opacity:0';
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      ta.setSelectionRange(0, text.length);
      const ok = document.execCommand('copy');
      ta.remove();
      return ok;
    } catch (e) { return false; }
  }
  // file:// 下浏览器可能禁止脚本写剪贴板，退化为可手动复制的浮层
  function showCopyFallback(text) {
    const box = document.createElement('div');
    box.className = 'vt-copybox';
    box.innerHTML = '<div>浏览器未允许自动复制，请手动复制下面的链接</div>' +
      '<input readonly aria-label="当前页面链接"><button type="button">关闭</button>';
    const input = box.querySelector('input');
    input.value = text;
    document.body.appendChild(box);
    input.focus();
    input.select();
    box.querySelector('button').addEventListener('click', () => box.remove());
  }

  /* ---------- 3. 分享 ---------- */
  const shareBtn = $('#shareBtn');
  if (shareBtn) {
    shareBtn.addEventListener('click', async () => {
      const data = { title: document.title, text: '万象集 VANSHIO · 视觉资产库', url: location.href };
      try {
        if (navigator.share) { await navigator.share(data); return; }
      } catch (e) {
        if (e && e.name === 'AbortError') return;
      }
      const ok = await copyText(location.href);
      if (ok) toast('链接已复制，可以分享了');
      else showCopyFallback(location.href);
    });
  }

  /* ---------- 4. 明暗切换 ---------- */
  const THEME_KEY = 'vanshio-theme';
  const themeBtn = $('#themeBtn');
  function applyTheme(t) {
    document.documentElement.dataset.theme = t;
    try { localStorage.setItem(THEME_KEY, t); } catch (e) {}
    if (themeBtn) {
      const label = t === 'dark' ? '切换到浅色' : '切换到深色';
      themeBtn.setAttribute('aria-label', label);
      themeBtn.title = label;
      themeBtn.classList.toggle('is-dark', t === 'dark');
    }
  }
  applyTheme(document.documentElement.dataset.theme || 'light');
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      toast(next === 'dark' ? '已切换到深色' : '已切换到浅色');
    });
  }

  /* ---------- 5. 回到顶部 ---------- */
  const toTop = $('#toTop');
  if (toTop) {
    const content = $('.content');
    function update() {
      const y = Math.max(window.scrollY || 0, content ? content.scrollTop : 0);
      toTop.classList.toggle('show', y > (window.innerHeight || 600) * 0.6);
    }
    window.addEventListener('scroll', update, true);
    window.addEventListener('resize', update);
    update();
    toTop.addEventListener('click', () => {
      if (content && content.scrollTop > 0) content.scrollTo({ top: 0, behavior: 'smooth' });
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
})();
