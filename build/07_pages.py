# -*- coding: utf-8 -*-
"""生成八个飞书类目 + 字体类目的视觉库页面，统一外壳。"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TPL = '''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>万象集 VANSHIO</title>
<link rel="stylesheet" href="css/app.css">
</head>
<body class="lib-page" data-cat="{cid}">

<header class="site-head lib-head">
  <a class="brand" href="index.html" title="返回首页">
    <span class="mark"></span>
    <span class="brand-txt"><strong>万象集 <span class="brand-en">VANSHIO</span></strong><small>CATEGORY</small></span>
  </a>
  <nav class="crumb"></nav>
  <div class="search-wrap">
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m16.5 16.5 4 4"/></svg>
    <input id="q" type="search" placeholder="搜风格词、编号、分组…" autocomplete="off">
    <kbd>/</kbd>
  </div>
</header>

<div class="shell">
  <aside class="sidebar">
    <div class="side-head">
      <div class="side-icon"></div>
      <div class="side-eyebrow"></div>
      <h2 class="side-name"></h2>
      <p class="side-sub"></p>
      <p id="sideCount" style="margin-top:8px"></p>
    </div>
    <nav class="side-nav" id="sideNav"></nav>
    <div class="side-foot">
      <span class="side-key"><kbd>/</kbd> 搜索</span>
      <span class="side-key"><kbd>Esc</kbd> 关闭详情</span>
    </div>
  </aside>

  <main class="content" id="content">
    <div id="contentBlocks"></div>
    <p id="empty" class="empty" hidden>没有匹配的内容，换个词试试。</p>
    <div class="content-foot" id="sourceTxt"></div>
  </main>
</div>

<aside id="drawer" class="drawer" hidden>
  <button id="close" class="close" aria-label="关闭">
    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>
  </button>
  <div class="drawer-body" id="drawerBody"></div>
</aside>
<div id="scrim" class="scrim" hidden></div>

<script src="js/config.js"></script>
<script src="data/lark_dataset.js"></script>
<script src="js/lib.js"></script>
</body>
</html>
'''

for cid in ("material", "photography", "design", "art", "lighting", "lens", "font", "color"):
    with open(os.path.join(ROOT, cid + ".html"), "w", encoding="utf-8") as f:
        f.write(TPL.format(cid=cid))
    print("generated", cid + ".html")
