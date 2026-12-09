# 幂等：给 9 个内页在 head.js 之前插入 mobile-nav.js
# 必须在 lib.js / handdraw.js 之后（读取已渲染的 #sideNav），head.js 之前或之后均可。
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ['material', 'photography', 'design', 'art', 'lighting',
         'lens', 'font', 'color', 'handdraw']
TAG = '<script src="js/mobile-nav.js"></script>'
anchor = '<script src="js/head.js"></script>'

changed = 0
for name in FILES:
    p = ROOT / (name + '.html')
    s = p.read_text(encoding='utf-8')
    if TAG in s:
        continue
    if anchor not in s:
        print('SKIP(anchor missing)', name)
        continue
    s = s.replace(anchor, TAG + '\n' + anchor, 1)
    p.write_text(s, encoding='utf-8')
    changed += 1
    print('updated', name)
print('total changed', changed)
