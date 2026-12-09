# -*- coding: utf-8 -*-
"""页头搜索统一：在 head-tools 内加入可展开的搜索按钮 + 输入框，
   移除内页原有的独立 search-wrap。保留 #q id 以兼容各页脚本。幂等。"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PH = {
    'index.html': '搜大类、风格、提示词…',
    'handdraw.html': '搜编号、作者、画风、标签…',
}

SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
       'stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m16.5 16.5 4 4"/></svg>')


def block(ph: str) -> str:
    return (
        '  <div class="head-search" id="headSearch">\n'
        '    <button class="htool search-trigger" id="searchBtn" type="button" '
        'title="搜索" aria-label="搜索" aria-expanded="false">\n'
        f'      {SVG}\n'
        '    </button>\n'
        f'    <input id="q" class="head-search-input" type="search" placeholder="{ph}" '
        'autocomplete="off" tabindex="-1" aria-label="搜索">\n'
        '    <button class="head-search-clear" id="searchClear" type="button" '
        'aria-label="清空搜索" hidden>\n'
        '      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>\n'
        '    </button>\n'
        '  </div>\n'
    )


def upgrade(path: Path) -> bool:
    s = path.read_text(encoding='utf-8')
    if 'id="headSearch"' in s:
        return False
    changed = False
    # 移除旧的独立搜索框（含其后换行）
    s2, n = re.subn(r'\n[ \t]*<div class="search-wrap">.*?</div>[ \t]*\n', '\n', s, count=1, flags=re.S)
    if n:
        s = s2
        changed = True
    # 在工具区开头插入新搜索组件
    old = '<div class="head-tools" id="headTools">\n'
    if old in s:
        s = s.replace(old, old + block(PH.get(path.name, '搜风格词、编号、分组…')), 1)
        changed = True
    if changed:
        path.write_text(s, encoding='utf-8')
    return changed


if __name__ == '__main__':
    for p in sorted(ROOT.glob('*.html')):
        print(('updated ' if upgrade(p) else 'skipped ') + p.name)
