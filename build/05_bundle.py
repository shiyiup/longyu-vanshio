# -*- coding: utf-8 -*-
"""把三份 tagged 数据 + 排版模板 + 图片清单合成前端可直接用的 dataset.js。

输出: data/dataset.js  (window.__VL__ = {...})
      data/dataset.json (同样的内容，便于脚本检查)
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
SRC = os.path.join(ROOT, "source")
ASSETS = os.path.join(ROOT, "assets")


def load(name, base=None):
    return json.load(open(os.path.join(base or D, name), encoding="utf-8"))


def parse_layout_md(path):
    raw = open(path, encoding="utf-8").read()
    zh = en = ""
    m = re.search(r"<!--\s*zh\s*-->(.*?)(?:<!--\s*en\s*-->|$)", raw, re.S)
    if m:
        zh = m.group(1).strip()
    m = re.search(r"<!--\s*en\s*-->(.*)$", raw, re.S)
    if m:
        en = m.group(1).strip()
    if not zh:
        fm = re.search(r'summary:\s*"(.*?)"\s*\n', raw, re.S)
        zh = fm.group(1).strip() if fm else ""
    return zh, en


def main():
    styles = load("styles.tagged.json")
    layouts = load("layouts.json", os.path.join(SRC, "references"))
    colors = load("colors.tagged.json")
    tones = load("tones.json", os.path.join(SRC, "references"))
    manifest = load("images.manifest.json")
    override = load("tags.override.json") if os.path.exists(os.path.join(D, "tags.override.json")) else {}

    groups, out_styles = [], []
    for s in styles:
        gid = s["number"][:2]
        if gid not in [g["id"] for g in groups]:
            raw = s.get("group", "")
            zh = raw.split(" ", 1)[-1].split(" / ")[0].strip()
            en = raw.split(" / ")[-1].strip() if " / " in raw else ""
            groups.append({"id": gid, "zh": zh, "en": en})
        ov = override.get(s["number"], {})
        tags = ov.get("tags", s["tags"])
        img = manifest["styles"].get(s["number"], {})
        out_styles.append({
            "id": s["number"],
            "group": gid,
            "ref": s.get("reference", ""),
            "name": s.get("generation_name", ""),
            "traits": s.get("traits", ""),
            "traitsPos": s.get("traits_pos", ""),
            "negative": s.get("negative", []),
            "tags": tags,
            "review": bool(s.get("needs_review")) and not ov,
            "img": {"thumb": f"assets/styles/{gid}/{s['number']}-thumb.webp",
                    "card": f"assets/styles/{gid}/{s['number']}-card.webp",
                    "w": img.get("card", [0, 0])[0], "h": img.get("card", [0, 0])[1]},
        })

    # 原图目录用复数（comic-storyboards / infographics / ...），JSON 分类用单数。
    # 以磁盘实际目录为准，避免两处命名不一致导致 146 张图裂图。
    def layout_dir(cat):
        base = os.path.join(ROOT, "assets", "layouts")
        if os.path.isdir(os.path.join(base, cat)):
            return cat
        if os.path.isdir(os.path.join(base, cat + "s")):
            return cat + "s"
        return cat

    out_layouts = []
    for l in layouts:
        md = os.path.join(SRC, "references", l["prompt_file"])
        zh, en = parse_layout_md(md) if os.path.exists(md) else ("", "")
        img = manifest["layouts"].get(l["id"], {})
        ldir = layout_dir(l["category"])
        out_layouts.append({
            "id": l["id"], "cat": l["category"], "name": l.get("name", ""),
            "nameEn": l.get("name_en", ""), "keywords": l.get("keywords", []),
            "zh": zh, "en": en,
            "img": {"thumb": f"assets/layouts/{ldir}/{l['id']}-thumb.webp",
                    "card": f"assets/layouts/{ldir}/{l['id']}-card.webp",
                    "w": img.get("card", [0, 0])[0], "h": img.get("card", [0, 0])[1]},
        })

    out_colors = [{
        "id": c["id"], "nameZh": c["name_zh"], "nameEn": c["name_en"],
        "cat": c["category"], "catZh": c["category_zh"],
        "quoteZh": c["quote_zh"], "quoteEn": c["quote_en"],
        "hex": c["hex"], "ramp": c["ramp"], "hsl": c["hsl"], "textOn": c["text_on"],
        "promptZh": c["prompt_zh"], "promptEn": c["prompt_en"],
        "img": f"assets/colors/{c['id']}.webp",
    } for c in colors]

    out_tones = [{
        "id": t["id"], "nameZh": t["name_zh"], "nameEn": t["name_en"],
        "catZh": t["category_zh"], "descZh": t["desc_zh"], "descEn": t["desc_en"],
        "img": f"assets/tones/{t['id']}.webp",
    } for t in tones]

    data = {
        "meta": {
            "version": "0.1.0-p0",
            "built": __import__("datetime").date.today().isoformat(),
            "counts": {"styles": len(out_styles), "layouts": len(out_layouts),
                       "colors": len(out_colors), "tones": len(out_tones)},
            "credit": {
                "author": "yang0",
                "repo": "https://github.com/yang0/handraw-style",
                "license": "MIT (with attribution requirement)",
            },
        },
        "groups": groups,
        "styles": out_styles,
        "layouts": out_layouts,
        "colors": out_colors,
        "tones": out_tones,
    }

    js = "window.__VL__=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
    open(os.path.join(D, "dataset.js"), "w", encoding="utf-8").write(js)
    json.dump(data, open(os.path.join(D, "dataset.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("counts:", data["meta"]["counts"])
    print("groups:", len(groups), [g["id"] for g in groups])
    print("dataset.js %.1f KB" % (os.path.getsize(os.path.join(D, "dataset.js")) / 1024))
    miss = [s["id"] for s in out_styles if not os.path.exists(os.path.join(ROOT, s["img"]["thumb"]))]
    print("缺缩略图:", len(miss), miss[:5])
    empty_layout = [l["id"] for l in out_layouts if not l["zh"]]
    print("排版模板缺正文:", len(empty_layout), empty_layout[:5])


if __name__ == "__main__":
    main()
