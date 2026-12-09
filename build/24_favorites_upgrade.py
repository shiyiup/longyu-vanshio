# -*- coding: utf-8 -*-
"""24_favorites_upgrade.py — 幂等给全部页面插入 js/favorites.js（置于 head.js 之后）。"""
import io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = '<script src="js/favorites.js"></script>'

pages = [f for f in os.listdir(ROOT) if f.endswith('.html')]
changed = []
for name in sorted(pages):
    p = os.path.join(ROOT, name)
    with io.open(p, 'r', encoding='utf-8') as f:
        html = f.read()
    if 'js/favorites.js' in html:
        print('skip', name)
        continue
    anchor = '<script src="js/head.js"></script>'
    if anchor not in html:
        print('NO ANCHOR', name)
        continue
    html = html.replace(anchor, anchor + '\n' + TAG, 1)
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(html)
    changed.append(name)
    print('done', name)
print('CHANGED', len(changed))
