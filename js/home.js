(() => {
  const $ = (s) => document.querySelector(s);
  const D = window.__VL__;
  const CATS = window.__CATS__;
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, c =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const counts = D.meta.counts;
  const handdrawTotal = counts.styles + counts.layouts + counts.colors + counts.tones;
  const LARK = window.__LARK__;
  const larkTotal = LARK ? Object.values(LARK.cats).reduce((a, c) => a + c.items.length, 0) : 0;
  const total = handdrawTotal + larkTotal;
  const libCount = 4 + (LARK ? Object.values(LARK.cats).reduce((a, c) => a + c.groups.length, 0) : 0);
  $('#heroStats').innerHTML = [
    [total, '项视觉资产'], [libCount, '个子画廊'], [CATS.length, '个大类']
  ].map(([n, label]) => `<div><b>${n}</b><small>${label}</small></div>`).join('');

  /* 海报拼贴：从风格库里挑三张调性不同的图，各自独立飘动 */
  const picks = ['FA-024', 'FB-015', 'FE-036'].map(id =>
    D.styles.find(s => s.id === id) || D.styles[0]);
  $('#posterArt').insertAdjacentHTML('afterbegin', picks.map((s, i) =>
    `<span class="pic" style="--i:${i}"><img src="${s.img.card}" alt="" loading="lazy"></span>`).join(''));

  const cover = D.styles.find(s => s.id === 'FB-008') || D.styles[30];
  const cover2 = D.styles.find(s => s.id === 'FC-012') || D.styles[60];

  // 每个类目取自己库里的两张代表图；手绘库沿用旧数据集
  function previewFor(c) {
    if (c.id === 'handdraw') return [cover.img.card, cover2.img.card];
    const lib = LARK && LARK.cats[c.id];
    if (lib && lib.items.length) {
      const a = lib.items[Math.floor(lib.items.length * 0.15)];
      const b = lib.items[Math.floor(lib.items.length * 0.6)];
      return [a.img, b.img];
    }
    return null;
  }
  const srcLabel = {
    handdraw: 'SOURCE / handraw-style · yang0',
    font: 'SOURCE / 即梦提示词手册 · 字体'
  };

  const cards = CATS.map(c => {
    const imgs = previewFor(c);
    const art = imgs
      ? `<span class="cat-preview"><img src="${imgs[0]}" alt="" loading="lazy"><img src="${imgs[1]}" alt="" loading="lazy"></span>`
      : `<span class="cat-glyph"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">${c.icon}</svg></span>`;
    const edge = `<span class="cat-edge">${srcLabel[c.id] || 'SOURCE / 即梦 2.1 提示词手册'}</span>`;
    return `
      <a class="cat-card cat-${c.id} is-ready" href="${c.href}"
         style="--tint:${c.tint}">
        <span class="cat-num" aria-hidden="true">${c.no}</span>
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
