"""从飞书《即梦提示词手册·响应词典》提取「设计/字体」章节的真实字体词条，
下载效果图，重建字体类目数据（替换此前自建的 font_items.json）。

用法：python build/12_font_lark.py（自包含：自动拉取飞书文档）
"""
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "data/_font_doc.md")
OUTDIR = os.path.join(ROOT, "assets/fonts/lark")
TMP = os.path.join(ROOT, "data/_font_tmp")
OUTJSON = os.path.join(ROOT, "data/font_items.json")
FONT_WIKI = "https://bytedance.larkoffice.com/wiki/HXHnwFQrWigul8kTrvFcHxpNn2c"

NODE = r"C:\Users\Administrator\.workbuddy\binaries\node\versions\22.22.2-6\node.exe"
RUN = r"C:\Users\Administrator\.workbuddy\binaries\node\cli-connector-packages\node_modules\@larksuite\cli\scripts\run.js"

# 词条 -> (英文名, 分组, 提示词要点)
META = {
    "哥特体": ("Gothic", "西文字体", "中世纪哥特黑体，尖锐笔画，垂直密集，宗教与魔法氛围"),
    "像素字体": ("Pixel Font", "字形造型", "8-bit 像素点阵字，方块颗粒，复古电子游戏感"),
    "立体金属质感黑体": ("3D Metallic Sans", "质感特效", "粗黑体，3D 立体浮雕，镜面金属光泽，铬合金反射"),
    "英文花体": ("English Script", "西文字体", "英文花体书法，连笔涡卷，优雅婚礼请柬与商标感"),
    "创意手写体": ("Creative Handwriting", "质感特效", "自由手写涂鸦字体，笔触随性，个性签名与海报标题"),
    "可爱3D立体风格": ("Cute 3D Style", "质感特效", "圆润 3D 立体卡通字，糖果色，柔软塑料质感，可爱俏皮"),
    "Graffiti font": ("Graffiti", "西文字体", "街头涂鸦字体，喷漆笔触，气泡字与粗描边，嘻哈街头感"),
    "无衬线体": ("Sans-serif", "西文字体", "无衬线字体，笔画等粗，几何简洁，现代国际主义"),
    "有衬线体": ("Serif", "西文字体", "衬线字体，笔画有装饰脚，杂志出版与古典优雅气质"),
    "弯曲字体": ("Curved Type", "字形造型", "字形沿波浪曲线扭曲变形，流动弹性和动感"),
    "尖锐体": ("Sharp Type", "字形造型", "尖锐棱角字体，锋利三角形笔画，攻击性与速度感"),
    "金属字体": ("Metallic Type", "质感特效", "金属拉丝字面，冷色高光反射，工业科技感"),
    "细黑体": ("Light Sans", "中文字体", "中文细黑体，笔画纤细等粗，轻盈现代，适合小标题"),
    "粗圆体": ("Bold Round", "中文字体", "中文粗圆体，笔画粗壮末端圆润，亲和可爱"),
    "粗尖体": ("Bold Sharp", "中文字体", "中文粗尖体，笔画粗壮末端尖锐，力量感与冲击力"),
    "可爱体": ("Cute Type", "中文字体", "中文可爱体，圆润胖字形，童趣甜美，萌系设计"),
    "毛笔书法体": ("Brush Calligraphy", "中文字体", "中文毛笔书法，提按顿挫与飞白，传统东方气韵"),
    "黑体": ("Heiti Sans", "中文字体", "中文黑体，笔画等粗端正，屏幕上清晰可读，现代标准字体"),
}

GROUPS = [
    {"name": "西文字体", "en": "Latin Type", "desc": "哥特、花体、衬线与无衬线，西文字母的性格谱系"},
    {"name": "中文字体", "en": "Chinese Type", "desc": "黑体、圆体、书法体，汉字笔画的温度与力度"},
    {"name": "字形造型", "en": "Letterform", "desc": "点阵、弯曲、尖锐，把字形本身当作造型语言"},
    {"name": "质感特效", "en": "Texture & FX", "desc": "金属、3D 与手写特效，让文字拥有材质和体积"},
]

FONT_ORDER = ["哥特体", "像素字体", "立体金属质感黑体", "英文花体", "创意手写体",
              "可爱3D立体风格", "Graffiti font", "无衬线体", "有衬线体", "弯曲字体",
              "尖锐体", "金属字体", "细黑体", "粗圆体", "粗尖体", "可爱体",
              "毛笔书法体", "黑体"]

os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

# STEP 1: 拉取飞书文档（markdown 全文）并解析
print("fetching font wiki ...", flush=True)
p = subprocess.run(
    [NODE, RUN, "docs", "+fetch", "--doc", FONT_WIKI,
     "--doc-format", "markdown", "--as", "user"],
    capture_output=True, text=True, cwd=ROOT, timeout=180,
)
if p.returncode != 0 or '"ok": true' not in p.stdout:
    raise RuntimeError(f"fetch failed: {p.stdout[:150]} {p.stderr[:150]}")
envelope = json.loads(p.stdout)
text = envelope["data"]["document"]["content"]
open(DOC, "w", encoding="utf-8").write(text)
print("doc chars", len(text), flush=True)
lines = text.split("\n")
i = next(k for k, l in enumerate(lines) if l.strip() == "## 设计/字体")
j = next(k for k in range(i + 1, len(lines)) if re.match(r"^## ", lines[k]))
seg = "\n".join(lines[i + 1:j])
imgs = re.findall(r"!\[([^\]]*)\]\(https://feishu\.cn/file/([^)]+)\)", seg)
found = {name: tok for name, tok in imgs if name in META}
items = []
for n, name in enumerate(FONT_ORDER, 1):
    if name not in found:
        print("MISSING", name)
        continue
    en, grp, cue = META[name]
    items.append({
        "id": f"F-{n:03d}", "cat": "font", "group": grp,
        "name": name, "nameEn": en,
        "prompt": f"{name}，{cue}，文字设计",
        "sample": name,
        "promptFull": f"画面主体为“字体设计”四个字，采用{name}（{en}）风格。{cue}。字体清晰完整，居中构图，海报级排版。",
        "token": found[name],
        "img": f"assets/fonts/lark/F-{n:03d}.webp",
    })
print("parsed", len(items), "font entries")

# STEP 2: 下载效果图
def fetch(it):
    tok = it["token"]
    out = os.path.join(ROOT, it["img"])
    if os.path.exists(out):
        return tok, None
    raw = None
    for ext in (".jpg", ".png", ".webp"):
        if os.path.exists(os.path.join(TMP, tok + ext)):
            raw = os.path.join(TMP, tok + ext)
            break
    if not raw:
        p = subprocess.run(
            [NODE, RUN, "docs", "+media-preview", "--token", tok,
             "--output", os.path.join(TMP, tok), "--as", "user"],
            capture_output=True, text=True, timeout=90,
        )
        if p.returncode != 0 or '"ok": true' not in p.stdout:
            return tok, f"download failed: {p.stdout[:60]}"
        raw = next((os.path.join(TMP, tok + e) for e in (".jpg", ".png", ".webp")
                    if os.path.exists(os.path.join(TMP, tok + e))), None)
        if not raw:
            return tok, "no output file"
    try:
        im = Image.open(raw).convert("RGB")
        im.thumbnail((480, 480), Image.LANCZOS)
        im.save(out, "WEBP", quality=80, method=4)
    except Exception as e:
        return tok, f"convert failed: {e}"
    return tok, None

fail = []
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(fetch, it): it for it in items}
    for f in as_completed(futs):
        tok, err = f.result()
        if err:
            fail.append((tok, err))
print("download fail:", fail)

# STEP 3: 写出数据（不带 token 字段）
clean = [{k: v for k, v in it.items() if k != "token"} for it in items
         if os.path.exists(os.path.join(ROOT, it["img"]))]
json.dump({"items": clean, "groups": GROUPS}, open(OUTJSON, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("wrote", OUTJSON, len(clean), "items")
