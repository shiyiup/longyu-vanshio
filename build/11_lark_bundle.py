# -*- coding: utf-8 -*-
"""合成飞书八类 + 字体的前端数据集 data/lark_dataset.js。"""
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = json.load(open(os.path.join(ROOT, "data/lark_items.json"), encoding="utf-8"))
FONTS = json.load(open(os.path.join(ROOT, "data/font_items.json"), encoding="utf-8"))

GROUP_DESC = {
    "材料技法": "天然与人造材料的质感语言，从纸张织物到金属玻璃。",
    "电影摄影": "镜头、机位与胶片质感构成的电影画面。",
    "摄影名家": "以具体摄影师的视觉签名作为风格锚点。",
    "设计风格": "建筑、产品与平面设计的成体系风格。",
    "设计名家": "以设计师与stream流派署名的可复用视觉语言。",
    "艺术史": "从古希腊到现代的流派，抽成可调用的视觉母题。",
    "潮流艺术": "盲盒、动漫、二次元与当代潮流视觉。",
    "潮流艺术家": "潮流艺术家的标志性手法。",
    "艺术史名家": "艺术史人物的笔触与构图语言。",
    "国风·服饰": "传统服饰的形制、纹样与材质。",
    "国风·食物": "中式食物与器物的画面呈现。",
    "国风·技法": "国画、壁画、雕刻等传统技法。",
    "国风·器物": "器物造型与陈设的传统美学。",
    "国风·习俗": "节庆、仪式与生活场景。",
    "国风·植物": "梅兰竹菊等传统植物母题。",
    "国风·动物": "瑞兽、禽鸟与鱼虫的传统表现。",
    "国风·景观建筑": "山水、园林与古建筑的空间营造。",
    "光照": "光的方向、硬度、色温与时段。",
    "画质增强": "渲染引擎、清晰度与写实质感的强化词。",
    "镜头语言": "景别、机位、视角与构图方式。",
    "色彩": "色系、色调与配色的可复制规则。",
    "国风色彩": "来自传统颜料、器物与时节的色彩。",
}

# 每个类目的子画廊顺序（按数据首次出现顺序）
CAT_META = {
    "material": ("材料", "Material & Texture"),
    "photography": ("摄影", "Photography"),
    "design": ("设计", "Design"),
    "art": ("艺术", "Art & Movements"),
    "lighting": ("光照", "Lighting"),
    "lens": ("镜头", "Lens & Framing"),
    "color": ("色彩", "Color Systems"),
}

out = {}
for cat, items in ITEMS.items():
    groups = []
    for x in items:
        if x["group"] not in [g["id"] for g in groups]:
            groups.append({
                "id": x["group"],
                "name": x["group"],
                "desc": GROUP_DESC.get(x["group"], ""),
            })
    rows = []
    for x in items:
        img = f"assets/lark/{x['token']}.webp"
        rows.append({
            "id": x["id"], "cat": cat, "group": x["group"],
            "name": x["name"], "sample": x["sample"],
            "img": img,
            "full": f"{x['sample']}，{x['name']}",
        })
    zh, en = CAT_META[cat]
    out[cat] = {"zh": zh, "en": en, "groups": groups, "items": rows}

# 字体
fgroups = [{"id": g["name"], "name": g["name"], "en": g["en"], "desc": g["desc"]} for g in FONTS["groups"]]
out["font"] = {
    "zh": "字体", "en": "Typography",
    "groups": fgroups,
    "items": [{"id": x["id"], "cat": "font", "group": x["group"],
               "name": x["name"], "nameEn": x["nameEn"],
               "sample": x["sample"], "prompt": x["prompt"],
               "img": x["img"], "full": x["promptFull"]} for x in FONTS["items"]],
    "source": "字体词条与效果图来自飞书《即梦图片提示词手册 · 响应词典》「设计 / 字体」章节（个人学习索引）",
}

payload = {"meta": {"version": "2.0", "built": str(date.today())}, "cats": out}
js = "window.__LARK__ = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
path = os.path.join(ROOT, "data/lark_dataset.js")
open(path, "w", encoding="utf-8").write(js)
print("bundle", round(len(js) / 1024), "KB")
for c, v in out.items():
    print(f"  {c:12s} {len(v['items']):4d} items / {len(v['groups'])} groups")
