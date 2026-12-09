# -*- coding: utf-8 -*-
"""P0 数据体检：覆盖率、标签分布、体积、抽样。"""
import json
import os
import random
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
d = json.load(open(os.path.join(D, "dataset.json"), encoding="utf-8"))

styles = d["styles"]
rep = []
add = rep.append

add("# P0 数据体检报告\n")
add(f"构建日期：{d['meta']['built']}　版本：{d['meta']['version']}\n")
add("## 一、总量\n")
add("| 类型 | 数量 | 状态 |")
add("|---|---|---|")
add(f"| 风格 | {len(styles)} | 图片 {sum(1 for s in styles if os.path.exists(os.path.join(ROOT, s['img']['thumb'])))}/{len(styles)} 有缩略图 |")
add(f"| 排版图型 | {len(d['layouts'])} | 模板正文 {sum(1 for l in d['layouts'] if l['zh'])}/{len(d['layouts'])} 解析成功 |")
add(f"| 主题色 | {len(d['colors'])} | HEX 全部生成 |")
add(f"| 影调 | {len(d['tones'])} | — |")

size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(os.path.join(ROOT, "assets")) for f in fs)
add(f"\nassets 总体积 **{size/1024/1024:.1f} MB**；风格缩略图平均 "
    f"{sum(os.path.getsize(os.path.join(ROOT, s['img']['thumb'])) for s in styles)/len(styles)/1024:.0f} KB。\n")

add("## 二、标签分布\n")
dims = ["line", "medium", "palette", "density", "figure", "mood", "use"]
for k in dims:
    c = Counter()
    for s in styles:
        v = s["tags"][k]
        for x in (v if isinstance(v, list) else [v]):
            if x: c[x] += 1
    add(f"**{k}**（{len(c)} 类）：" + "、".join(f"{a} {b}" for a, b in c.most_common(8)) + "\n")

fallback = {"line": ["手绘线感", "无描边"], "palette": ["中性色域"], "density": ["均衡适中"],
            "figure": ["未限定", "人物主体"], "mood": ["未限定"], "use": ["未限定"]}
add("## 三、兜底标签占比（越高说明该维信息缺失越多）\n")
add("| 维度 | 兜底数 | 占比 |")
add("|---|---|---|")
for k, vals in fallback.items():
    n = sum(1 for s in styles if set(
        s["tags"][k] if isinstance(s["tags"][k], list) else [s["tags"][k]]) & set(vals))
    add(f"| {k} | {n} | {n/len(styles)*100:.0f}% |")

add(f"\n标记为待复核：**{sum(1 for s in styles if s['review'])}** 条（置信度低或无原文特质）。\n")

add("## 四、色值抽样\n")
for c in d["colors"][:8]:
    add(f"- {c['id']} {c['nameZh']} `{c['hex']}` 阶梯 {c['ramp'][0]} → {c['ramp'][-1]}")
add("")
add("> 色值取自色卡中位色并做了曝光/饱和补偿，属于“屏显还原值”，非品牌标准值；"
    "如有偏差可写入 `data/colors.override.json` 覆盖。\n")

add("## 五、随机抽样 20 条\n")
add("| 编号 | 生成名 | 参考 | 线条 | 媒介 | 色彩 | 人物 | 情绪 | 用途 |")
add("|---|---|---|---|---|---|---|---|---|")
random.seed(42)
for s in random.sample(styles, 20):
    t = s["tags"]
    j = lambda k: "/".join(t[k]) if isinstance(t[k], list) else t[k]
    add(f"| {s['id']} | {s['name'][:34]} | {s['ref'][:18]} | {j('line')} | {j('medium')} | "
        f"{j('palette')} | {j('figure')} | {j('mood')} | {j('use')} |")

os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
open(os.path.join(ROOT, "docs", "P0-数据体检报告.md"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
print("\n".join(rep))
