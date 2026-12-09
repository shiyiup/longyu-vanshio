# -*- coding: utf-8 -*-
"""一次性改造类目页页头：新 logo、去小字、大类菜单、分享/明暗按钮、回顶按钮。
   可重复运行（幂等）。index.html 已单独改造，不在本脚本范围内。"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

THEME_SCRIPT = ("<script>try{var _t=localStorage.getItem('vanshio-theme');"
                "if(_t==='dark'||_t==='light')document.documentElement.dataset.theme=_t}"
                "catch(e){}</script>\n")

BRAND = '''  <a class="brand" href="index.html" title="返回首页">
    <img class="mark" src="assets/logo.webp" alt="万象集" width="30" height="30">
    <span class="brand-txt"><strong>万象集 <span class="brand-en">VANSHIO</span></strong></span>
  </a>'''

NAV = '''  <nav class="head-nav" id="headNav" aria-label="全站分类">
    <div class="head-nav-list" id="headNavList"></div>
    <div class="head-nav-more-wrap" hidden>
      <button class="head-nav-more" id="headNavMore" type="button" aria-label="更多分类" aria-expanded="false">···</button>
      <div class="head-nav-dropdown" id="headNavDropdown" hidden></div>
    </div>
  </nav>'''

TOOLS = '''  <div class="head-tools" id="headTools">
    <button class="htool" id="shareBtn" type="button" title="分享" aria-label="分享">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="m8.2 10.8 7.6-4.4M8.2 13.2l7.6 4.4"/></svg>
    </button>
    <button class="htool" id="themeBtn" type="button" title="明暗切换" aria-label="明暗切换">
      <svg class="ico-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/></svg>
      <svg class="ico-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    </button>
  </div>'''

TO_TOP = '''
<button class="to-top" id="toTop" type="button" title="回到顶部" aria-label="回到顶部">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m6 14 6-6 6 6"/><path d="M12 8v11"/></svg>
</button>'''


def upgrade(path: Path):
    s = path.read_text(encoding='utf-8')
    changed = False

    # 主题初始化（放在样式表之前，避免首屏闪烁）
    if 'vanshio-theme' not in s:
        s = s.replace('<link rel="stylesheet" href="css/app.css">',
                      THEME_SCRIPT + '<link rel="stylesheet" href="css/app.css">', 1)
        changed = True

    # 保留搜索框
    m = re.search(r'[ \t]*<div class="search-wrap">.*?</div>\n', s, re.S)
    search = m.group(0).rstrip('\n') if m else ''
    if 'id="headNav"' not in s:
        header = ('<header class="site-head lib-head">\n' + BRAND + '\n' + NAV + '\n'
                  + (search + '\n' if search else '') + TOOLS + '\n</header>')
        s = re.sub(r'<header class="site-head[^"]*">.*?</header>',
                   lambda _m: header, s, count=1, flags=re.S)
        changed = True

    # 回顶按钮
    if 'id="toTop"' not in s:
        idx = s.find('\n<script src=')
        if idx != -1:
            s = s[:idx] + '\n' + TO_TOP + s[idx:]
            changed = True

    # 统一脚本：config 需先于 head.js（手绘页原本没引入 config）
    if 'js/head.js' not in s:
        if 'js/config.js' not in s:
            s = s.replace('<script src="js/handdraw.js"></script>',
                          '<script src="js/config.js"></script>\n<script src="js/handdraw.js"></script>', 1)
        last = '<script src="js/handdraw.js"></script>' if 'js/handdraw.js' in s else '<script src="js/lib.js"></script>'
        s = s.replace(last, last + '\n<script src="js/head.js"></script>', 1)
        changed = True

    if changed:
        path.write_text(s, encoding='utf-8')
    return changed


if __name__ == '__main__':
    for p in sorted(ROOT.glob('*.html')):
        if p.name == 'index.html':
            continue
        print(('updated ' if upgrade(p) else 'skipped ') + p.name)
