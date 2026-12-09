(() => {
  const $ = (s) => document.querySelector(s);
  const c = window.__CAT_BY_ID__[document.body.dataset.cat];
  if (!c) return;

  document.title = c.zh + ' · 万象集';
  const icon = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">${c.icon}</svg>`;

  $('.side-icon').innerHTML = icon;
  $('.side-eyebrow').textContent = 'CATEGORY ' + c.no;
  $('.side-name').textContent = c.zh;
  $('.side-sub').textContent = c.en;
  $('#plannedNav').innerHTML = c.planned.map((p, i) =>
    `<button disabled><span class="nav-no">${String(i + 1).padStart(2, '0')}</span>${p}<span class="soon-tag">待接入</span></button>`).join('');

  const hero = $('#soonHero');
  hero.style.setProperty('--tint', c.tint);
  $('#soonIcon').innerHTML = icon;
  $('#soonNo').textContent = 'CATEGORY ' + c.no + ' / ' + c.en.toUpperCase();
  $('#soonTitle').textContent = c.zh;
  $('#soonEn').textContent = c.en;
  $('#soonDesc').textContent = c.detail;
  $('#soonSummary').textContent = c.summary;
  $('#planGrid').innerHTML = c.planned.map((p, i) =>
    `<div><span class="mono">${String(i + 1).padStart(2, '0')}</span><b>${p}</b></div>`).join('');
})();
