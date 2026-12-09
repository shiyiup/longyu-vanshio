# -*- coding: utf-8 -*-
"""把原图压成网页用的两档 webp（thumb / card），并输出尺寸清单。

输入: source/images/{individual,colors,tones,layouts}
输出: assets/styles/{组}/{编号}-{thumb,card}.webp
      assets/colors/{id}.webp + sheets
      assets/tones/{id}.webp
      assets/layouts/{类}/{id}-{thumb,card}.webp
"""
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source", "images")
DST = os.path.join(ROOT, "assets")

SPECS = {"thumb": (420, 72), "card": (960, 84)}


def conv(src, dst_base, name):
    size = {}
    for tag, (maxpx, q) in SPECS.items():
        im = Image.open(src).convert("RGB")
        w, h = im.size
        scale = maxpx / max(w, h)
        if scale < 1:
            im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
        out = os.path.join(dst_base, f"{name}-{tag}.webp")
        im.save(out, "WEBP", quality=q, method=6)
        size[tag] = [im.size[0], im.size[1], os.path.getsize(out)]
    return size


def single(src, dst, maxpx=520, q=84):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    scale = maxpx / max(w, h)
    if scale < 1:
        im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    im.save(dst, "WEBP", quality=q, method=6)
    return [im.size[0], im.size[1], os.path.getsize(dst)]


def main():
    manifest = {"styles": {}, "layouts": {}, "colors": {}, "tones": {}}
    total = 0

    # 风格
    for grp in sorted(os.listdir(os.path.join(SRC, "individual"))):
        gdir = os.path.join(SRC, "individual", grp)
        if not os.path.isdir(gdir):
            continue
        out_dir = os.path.join(DST, "styles", grp)
        os.makedirs(out_dir, exist_ok=True)
        for f in sorted(os.listdir(gdir)):
            if not f.endswith(".webp"):
                continue
            sid = f[:-5]
            if sid.endswith("_grid"):
                continue
            m = conv(os.path.join(gdir, f), out_dir, sid)
            manifest["styles"][sid] = m
            total += sum(v[2] for v in m.values())

    # 排版
    ldir = os.path.join(SRC, "layouts")
    for cat in sorted(os.listdir(ldir)):
        cdir = os.path.join(ldir, cat)
        if not os.path.isdir(cdir):
            continue
        out_dir = os.path.join(DST, "layouts", cat)
        os.makedirs(out_dir, exist_ok=True)
        for f in sorted(os.listdir(cdir)):
            if not f.endswith(".webp"):
                continue
            lid = f[:-5]
            m = conv(os.path.join(cdir, f), out_dir, lid)
            manifest["layouts"][lid] = m
            total += sum(v[2] for v in m.values())

    # 色彩
    cdir = os.path.join(SRC, "colors")
    out_dir = os.path.join(DST, "colors")
    os.makedirs(out_dir, exist_ok=True)
    for f in sorted(os.listdir(cdir)):
        if not f.endswith(".webp"):
            continue
        cid = f[:-5]
        dst = os.path.join(out_dir, f"{cid}.webp")
        manifest["colors"][cid] = single(os.path.join(cdir, f), dst, 380 if not cid.startswith("sheet") else 960)
        total += manifest["colors"][cid][2]

    # 影调
    tdir = os.path.join(SRC, "tones")
    out_dir = os.path.join(DST, "tones")
    os.makedirs(out_dir, exist_ok=True)
    for f in sorted(os.listdir(tdir)):
        if not f.endswith(".webp"):
            continue
        tid = f[:-5]
        dst = os.path.join(out_dir, f"{tid}.webp")
        manifest["tones"][tid] = single(os.path.join(tdir, f), dst, 420)
        total += manifest["tones"][tid][2]

    json.dump(manifest, open(os.path.join(ROOT, "data", "images.manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    print(f"styles {len(manifest['styles'])} | layouts {len(manifest['layouts'])} | "
          f"colors {len(manifest['colors'])} | tones {len(manifest['tones'])}")
    print(f"assets 总大小 {total/1024/1024:.1f} MB")
    thumbs = [v["thumb"][2] for v in manifest["styles"].values()]
    print(f"风格缩略图 平均 {sum(thumbs)/len(thumbs)/1024:.0f} KB, 最大 {max(thumbs)/1024:.0f} KB")


if __name__ == "__main__":
    main()
