"""SEO 与可访问性批量修补（幂等）：
1. 每页差异化 <title> / description / canonical / Open Graph / favicon
2. 详情抽屉补 role="dialog" aria-modal="true"
3. <noscript> 降级提示 + 九大类静态链接（无 JS 时仍可导航）
4. 生成 sitemap.xml / robots.txt / 404.html
用法：python build/27_seo_a11y.py"""
import io
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://wxj.longyu.icu'
OG_IMG = SITE + '/docs/preview.png'

# 页面 → (类目名, 数据文件, 数据取值方式)
PAGES = {
    'index.html': ('万象集 VANSHIO', None, None),
    'handdraw.html': ('手绘风格', 'data/dataset.js', 'vl'),
    'material.html': ('材料', 'data/lark/material.js', 'lark'),
    'photography.html': ('摄影', 'data/lark/photography.js', 'lark'),
    'design.html': ('设计', 'data/lark/design.js', 'lark'),
    'art.html': ('艺术', 'data/lark/art.js', 'lark'),
    'lighting.html': ('光照', 'data/lark/lighting.js', 'lark'),
    'lens.html': ('镜头', 'data/lark/lens.js', 'lark'),
    'font.html': ('字体', 'data/lark/font.js', 'lark'),
    'color.html': ('色彩', 'data/lark/color.js', 'lark'),
}

NAV_LINKS = [('handdraw.html', '手绘风格'), ('material.html', '材料'), ('photography.html', '摄影'),
             ('design.html', '设计'), ('art.html', '艺术'), ('lighting.html', '光照'),
             ('lens.html', '镜头'), ('font.html', '字体'), ('color.html', '色彩')]


def load_json(path):
    s = io.open(os.path.join(ROOT, path), encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def counts_for(path, kind):
    if not path:
        return None
    d = load_json(path)
    if kind == 'vl':
        return len(d['styles']) + len(d['layouts']) + len(d['colors']) + len(d['tones'])
    return sum(len(c['items']) for c in d['cats'].values())


def meta_block(title, desc, canonical):
    return (
        '<title>%s</title>\n' % title +
        '<meta name="description" content="%s">\n' % desc +
        '<link rel="canonical" href="%s">\n' % canonical +
        '<link rel="icon" href="assets/logo.png">\n' +
        '<meta property="og:type" content="website">\n' +
        '<meta property="og:site_name" content="万象集 VANSHIO">\n' +
        '<meta property="og:title" content="%s">\n' % title +
        '<meta property="og:description" content="%s">\n' % desc +
        '<meta property="og:url" content="%s">\n' % canonical +
        '<meta property="og:image" content="%s">' % OG_IMG
    )


NOSCRIPT = (
    '<noscript><div class="empty" style="padding:24px">'
    '<b>万象集 VANSHIO 需要启用 JavaScript 才能浏览词条。</b><br>'
    '你仍可直接访问九大类：' +
    ' · '.join('<a href="%s">%s</a>' % (h, n) for h, n in NAV_LINKS) +
    '</div></noscript>'
)

changed = []
for page, (zh, dpath, kind) in PAGES.items():
    p = os.path.join(ROOT, page)
    if not os.path.exists(p):
        print('MISS', page)
        continue
    s = io.open(p, encoding='utf-8').read()
    before = s

    n = counts_for(dpath, kind)
    if page == 'index.html':
        title = '万象集 VANSHIO · 视觉风格资料库'
        desc = '九大类、1893 条词条的视觉风格资料库：手绘风格、材料、摄影、设计、艺术、光照、镜头、字体、色彩，可搜索、可复制提示词。'
    else:
        title = '%s · 万象集 VANSHIO' % zh
        desc = '%s类目共 %d 条词条，含效果图示意与可直接复制的提示词（GPT Image 2 / Midjourney / 即梦）。' % (zh, n or 0)

    canonical = SITE + ('/' if page == 'index.html' else '/' + page)

    # 先清掉旧的 meta，再整体替换 title 区块（顺序不能反，否则会删掉刚插入的）
    s = re.sub(r'<meta name="description"[^>]*>\s*', '', s)
    s = re.sub(r'<meta property="og:[^>]*>\s*', '', s)
    s = re.sub(r'<link rel="canonical"[^>]*>\s*', '', s)
    s = re.sub(r'<link rel="icon"[^>]*>\s*', '', s)
    s = re.sub(r'<title>.*?</title>\s*', lambda m: meta_block(title, desc, canonical) + '\n', s, count=1, flags=re.S)

    # 抽屉语义
    s = s.replace('<aside id="drawer" class="drawer" hidden>',
                  '<aside id="drawer" class="drawer" role="dialog" aria-modal="true" hidden>')

    # noscript 降级
    if '<noscript>' not in s:
        s = re.sub(r'(<body[^>]*>)', r'\1\n' + NOSCRIPT, s, count=1)

    if s != before:
        io.open(p, 'w', encoding='utf-8', newline='').write(s)
        changed.append(page)

# sitemap.xml
urls = [SITE + '/'] + [SITE + '/' + h for h, _ in NAV_LINKS]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in urls:
    sm += '  <url><loc>%s</loc><changefreq>weekly</changefreq></url>\n' % u
sm += '</urlset>\n'
io.open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='').write(sm)

# robots.txt
io.open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8', newline='').write(
    'User-agent: *\nAllow: /\nDisallow: /build/\nDisallow: /data/\nDisallow: /docs/\n\nSitemap: %s/sitemap.xml\n' % SITE)

# 404.html
io.open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8', newline='').write(
    '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
    '<title>页面不存在 · 万象集 VANSHIO</title>\n'
    '<link rel="icon" href="assets/logo.png">\n'
    '<link rel="stylesheet" href="css/app.css">\n</head>\n<body>\n'
    '<main style="max-width:640px;margin:14vh auto;padding:0 24px;text-align:center">\n'
    '<p class="mono" style="letter-spacing:.2em;color:var(--tx-3)">404</p>\n'
    '<h1 style="font-size:28px;margin:8px 0 12px">这个页面不在万象集里</h1>\n'
    '<p style="color:var(--tx-2)">链接可能已变更或输入有误。</p>\n'
    '<p style="margin-top:28px"><a href="index.html" style="color:var(--cinnabar)">返回首页</a></p>\n'
    '</main>\n</body>\n</html>\n')

print('页面已更新:', ', '.join(changed))
print('已生成: sitemap.xml, robots.txt, 404.html')
