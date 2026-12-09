/* 性能拆分：
   1. data/home_data.js     首页只需要的计数 + 海报/代表图路径（替换 1.29MB 全量数据）
   2. data/search_index.js  首页全站搜索建议用的轻量索引
   3. data/lark/<cat>.js    八个类目各自的数据文件，类目页不再下载全量 740KB
   用法：node build/25_perf_split.js */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');

/* 在沙箱里跑浏览器风格的赋值脚本，拿到 window.__CATS__ / __VL__ / __LARK__ */
const ctx = { window: {} };
vm.createContext(ctx);
['js/config.js', 'data/dataset.js', 'data/lark_dataset.js'].forEach(f => vm.runInContext(read(f), ctx, { filename: f }));
const CATS = ctx.window.__CATS__;
const VL = ctx.window.__VL__;
const LARK = ctx.window.__LARK__;
if (!CATS || !VL || !LARK) throw new Error('数据文件缺失，先跑 05_bundle.py / 11_lark_bundle.py');

const lower = (a) => a.filter(Boolean).join(' ').toLowerCase();
const fileOf = (cid) => (CATS.find(c => c.id === cid) || {}).href || cid + '.html';

/* ---------- 1. home_data ---------- */
const handdrawTotal = VL.styles.length + VL.layouts.length + VL.colors.length + VL.tones.length;
const larkCats = Object.keys(LARK.cats);
const larkTotal = larkCats.reduce((a, c) => a + LARK.cats[c].items.length, 0);
const libCount = 4 + larkCats.reduce((a, c) => a + LARK.cats[c].groups.length, 0);

const pick = (id, fallbackIdx) => VL.styles.find(s => s.id === id) || VL.styles[fallbackIdx];
const posters = ['FA-024', 'FB-015', 'FE-036'].map((id, i) => pick(id, i).img.card);
const previews = { handdraw: [pick('FB-008', 30).img.card, pick('FC-012', 60).img.card] };
larkCats.forEach(cid => {
  const items = LARK.cats[cid].items;
  if (!items.length) return;
  previews[cid] = [items[Math.floor(items.length * 0.15)].img, items[Math.floor(items.length * 0.6)].img];
});

const home = { total: handdrawTotal + larkTotal, libCount, catCount: CATS.length, posters, previews };
fs.writeFileSync(path.join(ROOT, 'data/home_data.js'),
  '/* 首页轻量数据：由 build/25_perf_split.js 生成，请勿手改 */\nwindow.__HOME__ = ' + JSON.stringify(home) + ';\n');

/* ---------- 2. search_index ---------- */
const idx = [];
CATS.forEach(c => idx.push({
  kind: '大类', name: c.zh + (c.en ? ' · ' + c.en : ''), from: '分类入口',
  href: c.href, ix: lower([c.zh, c.en, c.summary, c.detail])
}));
(VL.styles || []).forEach(s => idx.push({
  kind: '风格', name: s.name || s.ref, from: '手绘风格', href: 'handdraw.html#' + s.id,
  ix: lower([s.id, s.name, s.ref, s.nameEn, ...Object.values(s.tags || {}).flat()])
}));
(VL.layouts || []).forEach(x => idx.push({
  kind: '图型', name: x.name, from: '手绘风格', href: 'handdraw.html#' + x.id,
  ix: lower([x.id, x.name, x.nameEn, ...(x.keywords || [])])
}));
(VL.colors || []).forEach(x => idx.push({
  kind: '色彩', name: x.nameZh, from: '手绘风格', href: 'handdraw.html#' + x.id,
  ix: lower([x.id, x.nameZh, x.nameEn, x.hex])
}));
(VL.tones || []).forEach(x => idx.push({
  kind: '影调', name: x.nameZh, from: '手绘风格', href: 'handdraw.html#' + x.id,
  ix: lower([x.id, x.nameZh, x.nameEn])
}));
larkCats.forEach(cid => {
  const c = LARK.cats[cid];
  const kind = c.zh.replace(/风格|技法|语言|增强$/g, '') || '词条';
  const file = fileOf(cid);
  c.items.forEach(x => idx.push({
    kind, name: x.name, from: c.zh, href: file + '#' + x.id,
    // 不索引提示词全文：那是 500KB+ 的体积，类目页内搜索仍支持全文
    ix: lower([x.id, x.name, x.nameEn, x.group, x.sample])
  }));
});
fs.writeFileSync(path.join(ROOT, 'data/search_index.js'),
  '/* 首页全站搜索索引：由 build/25_perf_split.js 生成，请勿手改 */\nwindow.__SEARCH_INDEX__ = ' + JSON.stringify(idx) + ';\n');

/* ---------- 3. 按类目拆分 lark 数据 ---------- */
const outDir = path.join(ROOT, 'data/lark');
fs.mkdirSync(outDir, { recursive: true });
const sizes = {};
larkCats.forEach(cid => {
  const payload = { meta: LARK.meta, cats: { [cid]: LARK.cats[cid] } };
  const f = path.join(outDir, cid + '.js');
  fs.writeFileSync(f, '/* ' + cid + ' 类目数据：由 build/25_perf_split.js 生成，请勿手改 */\nwindow.__LARK__ = ' + JSON.stringify(payload) + ';\n');
  sizes[cid] = fs.statSync(f).size;
});

/* ---------- 4. 改页面引用 ---------- */
let touched = 0;
const htmls = fs.readdirSync(ROOT).filter(f => f.endsWith('.html'));
htmls.forEach(f => {
  const p = path.join(ROOT, f);
  let s = fs.readFileSync(p, 'utf8');
  const before = s;
  if (f === 'index.html') {
    s = s.replace(/<script src="data\/dataset\.js"><\/script>\s*/, '');
    s = s.replace(/<script src="data\/lark_dataset\.js"><\/script>/,
      '<script src="data/home_data.js"></script>\n<script src="data/search_index.js"></script>');
  } else {
    const m = /data-cat="([a-z]+)"/.exec(s);
    if (m && s.includes('data/lark_dataset.js')) {
      s = s.replace('<script src="data/lark_dataset.js"></script>',
        '<script src="data/lark/' + m[1] + '.js"></script>');
    }
  }
  if (s !== before) { fs.writeFileSync(p, s); touched++; }
});

const kb = (n) => (n / 1024).toFixed(1) + 'KB';
console.log('home_data.js      ', kb(fs.statSync(path.join(ROOT, 'data/home_data.js')).size));
console.log('search_index.js   ', kb(fs.statSync(path.join(ROOT, 'data/search_index.js')).size), '(' + idx.length + ' 条)');
console.log('lark 拆分         ', Object.keys(sizes).map(k => k + ':' + kb(sizes[k])).join('  '));
console.log('页面引用已更新     ', touched, '个');
