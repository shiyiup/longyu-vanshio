(() => {
  const $ = (s) => document.querySelector(s);
  const CATS = window.__CATS__;
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, c =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  if (!CATS || !CATS.length) {
    const box = $('#catGrid') || document.body;
    box.insertAdjacentHTML('afterbegin', '<p class="empty">数据加载失败，请刷新页面重试。</p>');
    return;
  }

  /* 优先读轻量数据 data/home_data.js（约 1KB）；缺失时回退到全量数据现场计算 */
  const H = window.__HOME__;
  let total, libCount, posters, previews;
  if (H) {
    total = H.total; libCount = H.libCount; posters = H.posters; previews = H.previews;
  } else {
    const D = window.__VL__;
    const LARK = window.__LARK__;
    if (!D || !D.styles) {
      const box = $('#catGrid') || document.body;
      box.insertAdjacentHTML('afterbegin', '<p class="empty">数据加载失败，请刷新页面重试。</p>');
      return;
    }
    const counts = D.meta.counts;
    const handdrawTotal = counts.styles + counts.layouts + counts.colors + counts.tones;
    const larkTotal = LARK ? Object.values(LARK.cats).reduce((a, c) => a + c.items.length, 0) : 0;
    total = handdrawTotal + larkTotal;
    libCount = 4 + (LARK ? Object.values(LARK.cats).reduce((a, c) => a + c.groups.length, 0) : 0);
    const pick = (id, i) => D.styles.find(s => s.id === id) || D.styles[i];
    posters = ['FA-024', 'FB-015', 'FE-036'].map((id, i) => pick(id, i).img.card);
    previews = { handdraw: [pick('FB-008', 30).img.card, pick('FC-012', 60).img.card] };
    if (LARK) Object.keys(LARK.cats).forEach(cid => {
      const items = LARK.cats[cid].items;
      if (items.length) previews[cid] = [items[Math.floor(items.length * 0.15)].img, items[Math.floor(items.length * 0.6)].img];
    });
  }

  $('#heroStats').innerHTML = [
    [total, '项视觉资产'], [libCount, '个子画廊'], [CATS.length, '个大类']
  ].map(([n, label]) => `<div><b>${n}</b><small>${label}</small></div>`).join('');

  /* 海报拼贴：三张调性不同的图各自飘动。首屏视口内，不做懒加载，避免拖慢 LCP */
  $('#posterArt').insertAdjacentHTML('afterbegin', posters.map((url, i) =>
    `<span class="pic" style="--i:${i}"><img src="${esc(url)}" alt=""${i === 0 ? ' fetchpriority="high"' : ''}></span>`).join(''));

  const srcLabel = {
    handdraw: 'SOURCE / handraw-style · yang0',
    font: 'SOURCE / 即梦提示词手册 · 字体'
  };

  const cards = CATS.map(c => {
    const imgs = previews[c.id];
    const art = imgs
      ? `<span class="cat-preview"><img src="${esc(imgs[0])}" alt="" loading="lazy" decoding="async"><img src="${esc(imgs[1])}" alt="" loading="lazy" decoding="async"></span>`
      : `<span class="cat-glyph"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">${c.icon}</svg></span>`;
    const edge = `<span class="cat-edge">${srcLabel[c.id] || 'SOURCE / 即梦 2.1 提示词手册'}</span>`;
    return `
      <a class="cat-card cat-${c.id} is-ready" href="${esc(c.href)}"
         style="--tint:${esc(c.tint)}">
        <span class="cat-num" aria-hidden="true">${esc(c.no)}</span>
        ${art}
        <span class="cat-body">
          <span class="cat-top"><span class="cat-en">${esc(c.en)}</span>
            <span class="badge">已开放</span></span>
          <span class="cat-title">${esc(c.zh)}<i>↗</i></span>
          <span class="cat-summary">${esc(c.summary)}</span>
          <span class="cat-detail">${esc(c.detail)}</span>
        </span>
        ${edge}
      </a>`;
  }).join('');

  const note = `
    <div class="cat-note">
      <div class="note-head"><span class="mono">INDEX NOTES</span><b>怎么用这套库</b></div>
      <div class="note-steps">
        <div><span>01</span><p><b>选类目</b>九大类全部开放，共 ${total} 个词条可查。</p></div>
        <div><span>02</span><p><b>左侧选方向</b>点子画廊，右侧列表滑到对应位置。</p></div>
        <div><span>03</span><p><b>点开就复制</b>每张卡片展开详情，提示词一键带走。</p></div>
      </div>
    </div>`;

  $('#catGrid').innerHTML = `
    <div class="index-head">
      <b>INDEX</b><span>九大类目</span><span class="mono">01 — 09</span>
    </div>
    ${cards}`;

  // 「怎么用这套库」从网格中独立出来，放到九大类底部
  const howNote = $('#howNote');
  if (howNote) howNote.innerHTML = note;
})();
