# -*- coding: utf-8 -*-
"""从 36 张色彩卡片提取主色，生成 HEX / HSL / 明暗阶梯。

输入: source/references/colors.json + source/images/colors/*.webp
输出: data/colors.tagged.json
"""
import colorsys
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(ROOT, "data", "colors.tagged.json")


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(rgb):
    return "#%02X%02X%02X" % rgb


def dominant(path):
    """取画面中心区域的中位色：比众数更稳，不会被高光/投影带偏。
    优先取中明度区间的像素，避免整张卡偏暗时把色值拖黑。"""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    box = (int(w * 0.12), int(h * 0.12), int(w * 0.88), int(h * 0.88))
    im = im.crop(box).resize((80, 80))
    px = list(im.getdata())
    mid = [p for p in px if 0.22 * 255 <= max(p) <= 0.92 * 255]
    pool = sorted(mid if len(mid) > len(px) * 0.15 else px)
    n = len(pool)
    med = [(pool[n // 2][i] + pool[n // 2 - 1][i]) // 2 for i in range(3)]

    # 曝光补偿 + 提饱和：色卡本身是低曝光渲染图，直接取样会整体发闷
    r, g, b = [v / 255 for v in med]
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    if l < 0.62 and s > 0.25:
        l = l ** 0.72
    s = min(s * 1.18, 1.0)
    return tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(hh, l, s))


def ramp(rgb):
    """同色相明暗阶梯：1 最亮 -> 5 最暗"""
    r, g, b = [v / 255 for v in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    steps = []
    for target in (0.90, 0.74, l, max(l - 0.14, 0.12), max(l - 0.28, 0.06)):
        target = min(max(target, 0.05), 0.95)
        s2 = min(s * (0.75 if target > l else 1.0), 1.0)
        steps.append(rgb2hex(tuple(int(round(v * 255)) for v in
                                   colorsys.hls_to_rgb(h, target, s2))))
    return steps


def text_on(rgb):
    r, g, b = [v / 255 for v in rgb]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "#141414" if lum > 0.55 else "#FFFFFF"


def main():
    colors = json.load(open(os.path.join(SRC, "references", "colors.json"), encoding="utf-8"))
    out = []
    for c in colors:
        img = os.path.join(SRC, "images", "colors", os.path.basename(c["image"]))
        rgb = dominant(img)
        r, g, b = [v / 255 for v in rgb]
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        rec = dict(c)
        rec.update({
            "hex": rgb2hex(rgb),
            "rgb": list(rgb),
            "hsl": [round(h * 360), round(s * 100), round(l * 100)],
            "ramp": ramp(rgb),
            "text_on": text_on(rgb),
        })
        out.append(rec)

    ov_path = os.path.join(ROOT, "data", "colors.override.json")
    ov = json.load(open(ov_path, encoding="utf-8")) if os.path.exists(ov_path) else {}
    for rec in out:
        if rec["id"] in ov:
            rec["hex_sampled"] = rec["hex"]
            rec["hex"] = ov[rec["id"]]
            rgb = hex2rgb(rec["hex"])
            r, g, b = [v / 255 for v in rgb]
            h, l, s = colorsys.rgb_to_hls(r, g, b)
            rec.update({"rgb": list(rgb), "hsl": [round(h * 360), round(s * 100), round(l * 100)],
                        "ramp": ramp(rgb), "text_on": text_on(rgb), "calibrated": True})

    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in out:
        print(f'{r["id"]:6s} {r["name_zh"]:8s} {r["hex"]}  hsl{r["hsl"]}  {r["ramp"][0]}..{r["ramp"][-1]}')


if __name__ == "__main__":
    main()
