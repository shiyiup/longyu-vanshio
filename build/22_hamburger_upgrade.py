# -*- coding: utf-8 -*-
"""窄屏汉堡菜单：在 10 页 .head-tools 末尾（themeBtn 之后）加入汉堡按钮与下拉面板容器。
   菜单项由 head.js 依据 __CATS__ 渲染。幂等。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MENU = '''  <div class="head-menu" id="headMenu">
    <button class="htool menu-btn" id="menuBtn" type="button" title="分类菜单" aria-label="分类菜单" aria-expanded="false">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
    <div class="menu-panel" id="menuPanel" hidden></div>
  </div>
'''

def upgrade(path: Path) -> bool:
    s = path.read_text(encoding='utf-8')
    if 'id="menuBtn"' in s:
        return False
    # 锚点：themeBtn 块结束后，紧接 head-tools 的闭合 div
    # 形如：...themeBtn...</button>\n  </div>\n</header>
    marker = 'id="themeBtn"'
    i = s.find(marker)
    if i < 0:
        print('  !! 未找到 themeBtn:', path.name)
        return False
    # 从 themeBtn 起找其后第一个 </button>，再找再之后第一个 '  </div>'（head-tools 闭合）
    b = s.find('</button>', i)
    if b < 0:
        return False
    close = s.find('  </div>', b)
    if close < 0:
        return False
    # 在 head-tools 闭合 div 前插入菜单块
    s = s[:close] + MENU + s[close:]
    path.write_text(s, encoding='utf-8')
    return True

if __name__ == '__main__':
    for p in sorted(ROOT.glob('*.html')):
        print(('updated ' if upgrade(p) else 'skipped ') + p.name)
