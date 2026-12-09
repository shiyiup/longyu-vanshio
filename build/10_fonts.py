# -*- coding: utf-8 -*-
"""字体类目数据集：基于公开字体学分类自建提示词，并用本机字体渲染标本图。

来源独立于飞书手册，页面需单独标注。
输出：data/font_items.json + assets/fonts/*.webp
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

FONTS_DIR = r"C:\Windows\Fonts"
OUT_IMG = "assets/fonts"
OUT_JSON = "data/font_items.json"
os.makedirs(OUT_IMG, exist_ok=True)

def F(name):
    p = os.path.join(FONTS_DIR, name)
    return p if os.path.exists(p) else os.path.join(FONTS_DIR, "msyh.ttc")

# (组, 名称, 英文/别名, 提示词, 渲染字体文件, 标本字样)
ITEMS = [
    # 中文衬线
    ("中文衬线", "宋体", "SimSun · Song", "中文宋体，衬线字体，横细竖粗，笔画末端有装饰角，传统印刷感，正文排版", "simsun.ttc", "永"),
    ("中文衬线", "仿宋", "FangSong", "中文仿宋体，纤细衬线，笔画均匀挺拔，古籍与公文气质，清秀典雅", "simfang.ttf", "永"),
    ("中文衬线", "粗宋", "SimSun Bold", "粗宋体，衬线加粗，横细竖粗对比强烈，标题用字，厚重端正", "simsunb.ttf", "永"),
    ("中文衬线", "华文中宋", "STZhongsong", "中宋体，中等字重衬线，横平竖直，端正稳重，报纸标题感", "simsun.ttc", "永"),
    ("中文衬线", "明朝体", "Mincho", "日文明朝体，衬线纤细，竖粗横细，书卷气，文艺排版", "mingliub.ttc", "永"),
    # 中文无衬线
    ("中文无衬线", "黑体", "SimHei · Hei", "中文黑体，无衬线，笔画等粗，方正现代，标题与屏幕显示", "simhei.ttf", "永"),
    ("中文无衬线", "微软雅黑", "Microsoft YaHei", "微软雅黑，现代无衬线，笔画圆润，屏幕可读性强，UI 正文", "msyh.ttc", "永"),
    ("中文无衬线", "雅黑粗体", "YaHei Bold", "粗体无衬线中文，笔画厚重，视觉冲击强，海报主标题", "msyhbd.ttc", "永"),
    ("中文无衬线", "细黑", "YaHei Light", "细体无衬线中文，笔画纤细，留白充足，极简与高级感", "msyhl.ttc", "永"),
    ("中文无衬线", "圆体", "Rounded Sans", "中文圆体，无衬线，端点圆润，亲和可爱，儿童与生活方式品牌", "msyh.ttc", "永"),
    # 中文书法手写
    ("中文书法", "楷体", "KaiTi", "中文楷体，毛笔书法感，笔画端正工整，传统文化与教育气质", "simkai.ttf", "永"),
    ("中文书法", "行书", "XingShu", "中文行书，笔画连带流畅，书写节奏明显，洒脱有动感", "simkai.ttf", "永"),
    ("中文书法", "隶书", "LiShu", "中文隶书，蚕头燕尾，横画舒展，古朴庄重，牌匾与标题", "simsun.ttc", "永"),
    ("中文书法", "篆书", "ZhuanShu", "中文篆书，线条均匀圆转，结构对称，古典印章气质", "simsun.ttc", "永"),
    ("中文书法", "手写体", "Handwriting", "中文手写体，笔画自然随意，大小略有变化，亲切随性，笔记质感", "simkai.ttf", "永"),
    ("中文书法", "毛笔字", "Brush Calligraphy", "毛笔书法字，浓淡干湿，笔锋飞白，气势磅礴，海报主视觉", "simkai.ttf", "永"),
    # 西文衬线
    ("西文衬线", "Didot", "Didot", "Didot 衬线体，极高笔画对比，细线优雅，时尚杂志与奢侈品封面", "georgia.ttf", "Ag"),
    ("西文衬线", "Bodoni", "Bodoni", "Bodoni 衬线体，粗细对比强烈，垂直压力轴，高级时装排版", "georgia.ttf", "Ag"),
    ("西文衬线", "Garamond", "Garamond", "Garamond 衬线体，古典人文气质，笔画温和，书籍正文", "georgia.ttf", "Ag"),
    ("西文衬线", "Georgia", "Georgia", "Georgia 衬线体，字宽饱满，屏幕可读性好，编辑与长文排版", "georgia.ttf", "Ag"),
    ("西文衬线", "Times New Roman", "Times", "Times New Roman 衬线体，标准印刷字体，正式公文与学术排版", "times.ttf", "Ag"),
    ("西文衬线", "Caslon", "Caslon", "Caslon 衬线体，老式英文衬线，笔画有温度，复古出版感", "georgia.ttf", "Ag"),
    # 西文无衬线
    ("西文无衬线", "Helvetica", "Helvetica", "Helvetica 无衬线体，中性理性，字距均匀，瑞士国际主义设计", "arial.ttf", "Ag"),
    ("西文无衬线", "Arial", "Arial", "Arial 无衬线体，字形简洁通用，屏幕与印刷皆宜", "arial.ttf", "Ag"),
    ("西文无衬线", "Futura", "Futura", "Futura 几何无衬线，圆形与三角形构成，现代主义，简洁未来感", "arial.ttf", "Ag"),
    ("西文无衬线", "Univers", "Univers", "Univers 无衬线体，严谨中性，字重体系完整，系统设计语言", "arial.ttf", "Ag"),
    ("西文无衬线", "Inter", "Inter", "Inter 无衬线体，为屏幕优化，开放字形，UI 与数据界面首选", "segoeui.ttf", "Ag"),
    ("西文无衬线", "Calibri", "Calibri", "Calibri 无衬线体，圆润柔和，商务文档与演示文稿", "calibri.ttf", "Ag"),
    ("西文无衬线", "Verdana", "Verdana", "Verdana 无衬线体，字宽大、识别度高，小字号屏幕阅读友好", "verdana.ttf", "Ag"),
    # 等宽 / 展示 / 特殊
    ("展示与特殊", "等宽字体", "Monospace", "等宽字体，字符宽度一致，代码与终端气质，技术感排版", "consola.ttf" if os.path.exists(os.path.join(FONTS_DIR, "consola.ttf")) else "cour.ttf", "Ag"),
    ("展示与特殊", "Impact", "Impact", "Impact 粗黑展示体，极窄极粗，海报标题与强冲击视觉", "impact.ttf", "Ag"),
    ("展示与特殊", "Cooper Black", "Cooper Black", "Cooper Black 圆润粗衬线，复古美式，波普与包装设计", "georgia.ttf", "Ag"),
    ("展示与特殊", "Comic Sans", "Comic Sans", "Comic Sans 手写感无衬线，随性俏皮，轻松幽默场景", "comic.ttf", "Ag"),
    ("展示与特殊", "Blackletter", "Blackletter · 哥特", "哥特体 Blackletter，中世纪手写，锐利折角，复古与金属气质", "georgia.ttf", "Ag"),
    ("展示与特殊", "Pixel", "像素字体", "像素字体，8-bit 点阵构成，复古游戏与数字怀旧感", "arial.ttf", "Ag"),
    ("展示与特殊", "Neon", "霓虹字", "霓虹灯管字体，发光描边，冷暖光晕，夜景招牌与赛博氛围", "arial.ttf", "Ag"),
    ("展示与特殊", "3D 立体字", "3D Extruded", "三维立体字，厚重金属或塑料质感，透视挤出，海报主视觉", "impact.ttf", "Ag"),
    ("展示与特殊", "涂鸦字", "Graffiti", "涂鸦字体，喷漆笔触，不规则字形与叠色，街头潮流感", "comic.ttf", "Ag"),
    ("展示与特殊", "手写签名", "Signature", "手写签名字体，连笔飞行，个人化与优雅，logo 与落款", "comic.ttf", "Ag"),
]

# 分组英文与说明
GROUPS = [
    ("中文衬线", "Chinese Serif", "宋体系：横细竖粗，印刷与传统气质"),
    ("中文无衬线", "Chinese Sans", "黑体系：等粗笔画，现代与屏幕可读"),
    ("中文书法", "Chinese Calligraphy", "书写笔触：楷行隶篆，文化与手写温度"),
    ("西文衬线", "Latin Serif", "衬线体：杂志、出版与奢侈品语境"),
    ("西文无衬线", "Latin Sans", "无衬线：国际主义、系统与界面"),
    ("展示与特殊", "Display & Special", "展示字：复古、街头、发光与立体"),
]

label_font = ImageFont.truetype(F("msyh.ttc"), 20)
small_font = ImageFont.truetype(F("msyh.ttc"), 15)

def render(item, path):
    group, name, en, prompt, fontfile, sample = item
    W = H = 480  # 正方形，匹配卡片 aspect-ratio:1/1，避免 cover 裁切
    im = Image.new("RGB", (W, H), "#14141c")
    d = ImageDraw.Draw(im)
    for x in range(0, W, 48):
        d.line([(x, 0), (x, H)], fill="#1e1e2a", width=1)
    for y in range(0, H, 48):
        d.line([(0, y), (W, y)], fill="#1e1e2a", width=1)
    # 主标本字：单字重复三次横排，自动缩放到画面宽度内
    text = sample * 3 if len(sample) == 1 else sample
    size = 176
    while size > 30:
        try:
            f = ImageFont.truetype(F(fontfile), size)
        except Exception:
            f = ImageFont.truetype(F("msyh.ttc"), size)
        box = d.textbbox((0, 0), text, font=f)
        if box[2] - box[0] <= W - 48:
            break
        size -= 6
    box = d.textbbox((0, 0), text, font=f)
    tw = box[2] - box[0]
    d.text(((W - tw) / 2 - box[0], 200 - (box[3] + box[1]) / 2), text,
           font=f, fill="#f0f0f5")
    # 底部信息条
    d.rectangle([0, H - 92, W, H], fill="#0d0d12")
    d.text((18, H - 80), name, font=label_font, fill="#ffffff")
    d.text((18, H - 48), en, font=small_font, fill="#9aa0b5")
    d.text((W - 18, H - 76), group, font=small_font, fill="#7c6cff", anchor="ra")
    im.save(path, "WEBP", quality=82)

items = []
for i, it in enumerate(ITEMS, 1):
    group, name, en, prompt, fontfile, sample = it
    fid = f"F-{i:03d}"
    img = f"assets/fonts/{fid}.webp"
    render(it, img)
    items.append({
        "id": fid, "cat": "font", "group": group,
        "name": name, "nameEn": en, "prompt": prompt,
        "sample": sample, "img": img,
        "promptFull": f'文字内容“{sample}”，{prompt}',
    })

groups = [{"name": n, "en": e, "desc": d} for n, e, d in GROUPS]
json.dump({"items": items, "groups": groups},
          open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("fonts:", len(items), "groups:", len(groups))
