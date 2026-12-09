"""解析即梦 2.1 提示词手册（飞书文档 markdown）为八大类目结构化数据。

来源文档：https://bytedance.larkoffice.com/wiki/XL36w8sNkizafOklaLUckBWynQd
输出：data/lark_items.json
"""
import json
import re
from collections import OrderedDict

SRC = "data/_lark_doc.md"
OUT = "data/lark_items.json"

# 章节路径（h1/h2/h6）→ 类目 + 子画廊
MAP = {
    ("一. 风格", "材料技法"): ("material", "材料技法"),
    ("一. 风格", "电影摄影"): ("photography", "电影摄影"),
    ("一. 风格", "设计"): ("design", "设计风格"),
    ("一. 风格", "艺术史"): ("art", "艺术史"),
    ("一. 风格", "潮流艺术"): ("art", "潮流艺术"),
    ("二. 美学", "光照"): ("lighting", "光照"),
    ("二. 美学", "画质增强"): ("lens", "画质增强"),
    ("二. 美学", "镜头语言"): ("lens", "镜头语言"),
    ("二. 美学", "色彩"): ("color", "色彩"),
    ("三. **艺术家**", "潮流艺术"): ("art", "潮流艺术家"),
    ("三. **艺术家**", "电影摄影"): ("photography", "摄影名家"),
    ("三. **艺术家**", "设计"): ("design", "设计名家"),
    ("三. **艺术家**", "艺术史"): ("art", "艺术史名家"),
    ("四. 国风", "特色服饰"): ("art", "国风·服饰"),
    ("四. 国风", "特色食物"): ("art", "国风·食物"),
    ("四. 国风", "特色技法"): ("art", "国风·技法"),
    ("四. 国风", "国风色彩"): ("color", "国风色彩"),
    ("四. 国风", "其他特色元素", "器物"): ("art", "国风·器物"),
    ("四. 国风", "其他特色元素", "传统习俗"): ("art", "国风·习俗"),
    ("四. 国风", "其他特色元素", "植物"): ("art", "国风·植物"),
    ("四. 国风", "其他特色元素", "动物"): ("art", "国风·动物"),
    ("四. 国风", "其他特色元素", "景观/建筑"): ("art", "国风·景观建筑"),
}

PREFIX = {
    "material": "M", "photography": "P", "design": "D", "art": "A",
    "lighting": "L", "lens": "S", "color": "C",
}

text = open(SRC, encoding="utf-8").read()
lines = text.split("\n")

# 先按标题切段，记录标题层级路径
heads = []
for i, ln in enumerate(lines):
    m = re.match(r"^(#{1,6})\s+(.*?)\s*$", ln)
    if m:
        heads.append((i, len(m.group(1)), m.group(2).strip()))
heads.append((len(lines), 0, "END"))

sections = []
for (i, lv, name), (j, _, _) in zip(heads, heads[1:]):
    sections.append((lv, name, "\n".join(lines[i + 1:j])))

# 维护 h1/h2/h6 路径
path = {}
result = OrderedDict()
seen = {}

for lv, name, body in sections:
    if lv in (1, 2, 6):
        path[lv] = name
        for k in list(path):
            if k > lv:
                del path[k]
    key = tuple(path[k] for k in sorted(path) if k in (1, 2, 6))
    if key not in MAP:
        continue
    cat, group = MAP[key]

    # 段内按 Prompt 示例与图片顺序解析
    sample = "一只猫"
    for raw in body.split("\n"):
        pm = re.match(r'^>\s*Prompt[：:]\s*(.+?)\s*$', raw)
        if pm:
            sample = pm.group(1)
        for nm, token in re.findall(r'!\[([^\]]*)\]\(https://feishu\.cn/file/([^)]+)\)', raw):
            nm = nm.strip()
            if not nm:
                continue
            cat_list = result.setdefault(cat, [])
            seq = seen.get(cat, 0) + 1
            seen[cat] = seq
            cat_list.append({
                "id": f"{PREFIX[cat]}-{seq:03d}",
                "cat": cat,
                "group": group,
                "name": nm,
                "prompt": nm,
                "sample": sample,
                "token": token,
            })

json.dump(result, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for cat, items in result.items():
    groups = OrderedDict()
    for x in items:
        groups.setdefault(x["group"], 0)
        groups[x["group"]] += 1
    print(f"{cat:12s} {len(items):4d} 条  " + " / ".join(f"{g}:{n}" for g, n in groups.items()))
print("TOTAL", sum(len(v) for v in result.values()))
