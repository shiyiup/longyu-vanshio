/* 收藏功能：卡片星标收藏 + 收藏面板。
   存储适配器说明：当前为本地 localStorage 持久化（云服务开通确认被取消后的
   sanctioned 本地实现）。云服务开通后，仅需把 store.load/save 换成
   cloud.database 读写（createWorkBuddyCloud 初始化见云服务 skill），
   其余 UI 逻辑不变。 */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const KEY = 'vanshio-favs-v1';
  const MAX = 300;

  /* ---------- 存储适配器（云端切换点） ---------- */
  const store = {
    load() {
      try {
        const v = JSON.parse(localStorage.getItem(KEY));
        if (!Array.isArray(v)) return [];                        // 脏数据不能让后续 map 抛错
        return v.filter(f => f && typeof f.id === 'string');
      } catch (e) { return []; }
    },
    save(list) {
      try { localStorage.setItem(KEY, JSON.stringify(list.slice(0, MAX))); return true; }
      catch (e) { return false; }                               // 配额满 / 隐私模式
    }
  };

  let favs = store.load();
  const ids = () => new Set(favs.map(f => f.id));

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, c =>
      ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  /* ---------- 数据采集 ---------- */
  function cardInfo(card) {
    const id = card.dataset.id;
    if (!id) return null;
    const nm = $('.nm', card);
    const idline = $('.id', card);
    const thumb = $('.thumb', card);
    return {
      id,
      name: nm ? nm.textContent.replace(/\s+/g, ' ').trim() : id,
      sub: idline ? idline.textContent.trim() : '',
      img: thumb ? thumb.getAttribute('src') : '',
      href: (location.pathname.split('/').pop() || 'index.html')
    };
  }

  function toggle(card) {
    const info = cardInfo(card);
    if (!info) return null;
    const i = favs.findIndex(f => f.id === info.id);
    const prev = favs.slice();
    if (i >= 0) favs.splice(i, 1);
    else favs.unshift(Object.assign({ ts: Date.now() }, info));
    if (!store.save(favs)) {
      favs = prev;                                   // 写入失败回滚，避免界面与存储不一致
      toast('收藏保存失败：浏览器存储已满或被禁用');
      return null;
    }
    syncAll();
    return i < 0;
  }

  /* ---------- 卡片星标注入 ---------- */
  const STAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3.6 2.6 5.3 5.9.9-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.9L12 3.6Z"/></svg>';

  function injectCards(root) {
    const set = ids();                               // 每次注入只建一次集合
    $$('.card[data-id]', root || document).forEach(card => {
      const on = set.has(card.dataset.id);
      let star = $('.fav-star', card);
      if (star) {
        star.classList.toggle('on', on);
        star.setAttribute('aria-pressed', String(on));
        star.title = on ? '取消收藏' : '收藏';
        return;
      }
      star = document.createElement('button');
      star.type = 'button';
      star.className = 'fav-star' + (on ? ' on' : '');
      star.setAttribute('aria-pressed', String(on));
      star.setAttribute('aria-label', '收藏');
      star.title = on ? '取消收藏' : '收藏';
      star.innerHTML = STAR;
      star.addEventListener('click', e => {
        e.preventDefault();
        e.stopPropagation();
        const added = toggle(card);
        if (added === null) return;                   // 保存失败，toast 已提示
        star.classList.toggle('on', added);
        star.setAttribute('aria-pressed', String(added));
        star.title = added ? '取消收藏' : '收藏';
        toast(added ? '已收藏' : '已取消收藏');
      });
      card.appendChild(star);
    });
  }

  // 渲染/搜索过滤会重建卡片 → observer 补注入并刷新选中态（去抖）
  let injTimer;
  const mo = new MutationObserver(() => {
    clearTimeout(injTimer);
    injTimer = setTimeout(() => injectCards(), 120);
  });

  /* ---------- 浮动入口 + 面板 ---------- */
  let fab, fabCount, sheet, scrim, listEl, emptyEl, titleEl;
  const CATS = window.__CATS__ || [];

  function catName(href) {
    const c = CATS.find(x => x.href === href);
    return c ? c.zh : '';
  }

  function buildUI() {
    if (fab) return;
    fab = document.createElement('button');
    fab.type = 'button';
    fab.className = 'fav-fab';
    fab.title = '我的收藏';
    fab.setAttribute('aria-label', '我的收藏');
    fab.innerHTML = STAR + '<b class="fav-fab-count" hidden></b>';
    fabCount = $('.fav-fab-count', fab);
    fab.addEventListener('click', open);
    document.body.appendChild(fab);

    scrim = document.createElement('div');
    scrim.className = 'fav-scrim';
    scrim.hidden = true;
    document.body.appendChild(scrim);

    sheet = document.createElement('aside');
    sheet.className = 'fav-sheet';
    sheet.setAttribute('role', 'dialog');
    sheet.setAttribute('aria-label', '我的收藏');
    sheet.hidden = true;
    sheet.innerHTML =
      '<header class="fav-head"><div><small>COLLECTION</small><b>我的收藏 <span class="fav-num"></span></b></div>' +
      '<button type="button" class="fav-close" aria-label="关闭">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></header>' +
      '<div class="fav-list"></div>' +
      '<div class="fav-empty" hidden>还没有收藏。<br>点卡片左上角的星星，把喜欢的风格存起来。</div>';
    document.body.appendChild(sheet);
    listEl = $('.fav-list', sheet);
    emptyEl = $('.fav-empty', sheet);
    titleEl = $('.fav-num', sheet);
    $('.fav-close', sheet).addEventListener('click', close);
    scrim.addEventListener('click', close);
    listEl.addEventListener('click', e => {
      const del = e.target.closest('[data-del]');
      if (del) {
        e.preventDefault();
        e.stopPropagation();
        favs = favs.filter(f => f.id !== del.dataset.del);
        store.save(favs);
        render();
        syncAll();
        return;
      }
      const item = e.target.closest('[data-open]');
      if (item) {
        const f = favs.find(x => x.id === item.dataset.open);
        if (!f) return;
        const sep = f.href.includes('?') ? '&' : '?';
        location.href = f.href + sep + 'open=' + encodeURIComponent(f.id);
      }
    });
    document.addEventListener('keydown', e => {
      if (sheet.hidden) return;
      if (e.key === 'Escape') { e.stopPropagation(); close(); }
      else if (e.key === 'Tab') trapTab(e);
    });
  }

  function render() {
    buildUI();
    titleEl.textContent = favs.length ? `(${favs.length})` : '';
    emptyEl.hidden = !!favs.length;
    // 条目用真 button：可聚焦、可键盘触发；删除按钮作为兄弟节点，不嵌套
    listEl.innerHTML = favs.map(f =>
      '<div class="fav-item">' +
      '<button type="button" class="fav-open" data-open="' + esc(f.id) + '">' +
      (f.img ? `<img class="fav-thumb" src="${esc(f.img)}" loading="lazy" alt="">` : '<span class="fav-thumb fav-thumb-blank"></span>') +
      '<span class="fav-txt"><b>' + esc(f.name) + '</b><small>' + esc(f.sub || f.id) +
      (catName(f.href) ? ' · ' + esc(catName(f.href)) : '') + '</small></span></button>' +
      '<button type="button" class="fav-del" data-del="' + esc(f.id) + '" aria-label="取消收藏">' + STAR + '</button>' +
      '</div>').join('');
  }

  let lastFavTrigger = null;
  function trapTab(e) {
    const f = $$('button,[href],[tabindex]:not([tabindex="-1"])', sheet).filter(el => !el.disabled && el.offsetParent !== null);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
  function open() {
    render();
    sheet.hidden = false;
    scrim.hidden = false;
    document.body.classList.add('fav-open');
    sheet.setAttribute('aria-modal', 'true');
    lastFavTrigger = document.activeElement;
    const c = $('.fav-close', sheet);
    if (c) c.focus({ preventScroll: true });
  }
  function close() {
    if (!sheet || sheet.hidden) return;
    sheet.hidden = true;
    scrim.hidden = true;
    document.body.classList.remove('fav-open');
    if (lastFavTrigger && document.body.contains(lastFavTrigger)) lastFavTrigger.focus({ preventScroll: true });
    lastFavTrigger = null;
  }

  /* ---------- 轻提示 ---------- */
  let toastEl, toastTimer;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'fav-toast';
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 1400);
  }

  /* ---------- 全局同步 ---------- */
  function syncAll() {
    injectCards();
    if (fab) {
      fabCount.hidden = !favs.length;
      fabCount.textContent = favs.length > 99 ? '99+' : favs.length;
    }
    if (sheet && !sheet.hidden) render();
  }

  /* ---------- 跨页直达：?open=<id> ---------- */
  function handleOpenParam() {
    const openId = new URLSearchParams(location.search).get('open');
    if (!openId) return;
    let tries = 0;
    const t = setInterval(() => {
      const card = document.querySelector(`.card[data-id="${CSS.escape(openId)}"]`);
      if (card) { clearInterval(t); card.click(); }
      else if (++tries > 25) clearInterval(t);
    }, 200);
  }

  function start() {
    buildUI();
    injectCards();
    syncAll();
    mo.observe($('.content') || document.body, { childList: true, subtree: true });
    handleOpenParam();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
