"""为 assets/lark/*.webp 生成 240px 缩略图档位（网格用），抽屉大图仍用原图。
用法：python build/26_lark_thumbs.py
幂等：已存在且不比原图旧的缩略图会跳过。"""
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, 'assets', 'lark')
DST = os.path.join(SRC, 'thumb')
SIZE = 240
QUALITY = 74

os.makedirs(DST, exist_ok=True)
made = skipped = failed = 0
for name in sorted(os.listdir(SRC)):
    if not name.endswith('.webp'):
        continue
    src = os.path.join(SRC, name)
    dst = os.path.join(DST, name)
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        skipped += 1
        continue
    try:
        with Image.open(src) as im:
            im = im.convert('RGB')
            if im.width > SIZE or im.height > SIZE:
                im.thumbnail((SIZE, SIZE), Image.LANCZOS)
            im.save(dst, 'WEBP', quality=QUALITY, method=6)
        made += 1
    except Exception as e:  # 单张失败不影响整体
        failed += 1
        print('FAIL', name, e)

total = sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST))
print('made=%d skipped=%d failed=%d thumb_total=%.1fMB' % (made, skipped, failed, total / 1048576))
