# -*- coding: utf-8 -*-
"""把 styles.json 的纯文本 traits 拆成 7 维结构化标签。

策略：中文关键词 + 英文关键词（generation_name 多为英文描述）+ 分组先验。
解析顺序：traits(权重2) > generation_name(1) > reference(1)；再叠加分组先验。
输入: source/references/styles.json
输出: data/styles.tagged.json / data/tags.override.json
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source", "references", "styles.json")
OUT_DIR = os.path.join(ROOT, "data")

NEG_RE = re.compile(r"避免|不要|不准|禁止|严禁|杜绝|切勿")

DIMS = {
    "line": [
        ("细线精准", ["细线", "针管笔", "利落", "精准", "均匀", "工整", "流畅线",
                   "fine line", "precise line", "clean line", "crisp line", "thin line", "neat line"]),
        ("钢笔墨线", ["钢笔", "墨线", "墨水", "线描", "勾线",
                   "ink line", "ink drawing", "line art", "ink sketch", "brush pen", "line work", "clear line", "clear-line", "ligne claire"]),
        ("铅笔速写", ["铅笔", "炭笔", "素描", "速写", "草图",
                   "pencil", "charcoal", "sketch", "graphite"]),
        ("毛笔写意", ["毛笔", "水墨", "写意", "枯笔", "书法", "sumi", "brush stroke", "ink wash"]),
        ("毛边手抖", ["抖动", "不齐整", "不齐", "毛边", "粗糙线", "笔压", "歪斜",
                   "wobbly", "shaky line", "rough line", "loose line", "naive line"]),
        ("粗重黑线", ["粗线", "粗黑线", "粗重", "重线", "厚线",
                   "bold line", "thick line", "heavy outline", "bold outline"]),
        ("几何硬边", ["几何", "硬边", "矢量", "扁平", "棱角",
                   "geometric", "hard edge", "vector", "flat design", "angular"]),
        ("版刻刀味", ["木刻", "刀刻", "版画", "丝网", "刻痕",
                   "woodcut", "engraving", "linocut", "letterpress", "block print", "etching"]),
        ("色块无轮廓", ["无轮廓", "色块", "剪影", "平涂", "去线", "块面",
                    "silhouette", "color block", "flat color", "shape based"]),
        ("厚涂笔触", ["厚涂", "笔触明显", "肌理堆叠", "油画感",
                   "impasto", "painterly", "visible brushstroke", "thick paint"]),
    ],
    "medium": [
        ("水彩", ["水彩", "透明叠染", "水痕", "watercolor", "watercolour", "aquarelle"]),
        ("水粉", ["水粉", "gouache"]),
        ("油画厚涂", ["油画", "厚涂", "油彩", "oil paint", "oil on canvas", "impasto"]),
        ("丙烯", ["丙烯", "acrylic"]),
        ("蜡笔", ["蜡笔", "蜡质", "crayon", "wax crayon", "oil pastel"]),
        ("色粉", ["色粉", "粉笔", "粉画", "pastel", "chalk"]),
        ("彩铅", ["彩铅", "彩色铅笔", "colored pencil", "colour pencil"]),
        ("铅笔素描", ["铅笔", "素描", "炭笔", "pencil", "graphite", "charcoal drawing"]),
        ("墨水钢笔", ["墨水", "钢笔", "墨线", "ink", "pen and ink", "fountain pen"]),
        ("马克笔", ["马克笔", "marker", "copic"]),
        ("版画", ["版画", "木刻", "铜版", "石版", "丝网印", "丝印",
                "printmaking", "woodcut", "engraving", "etching", "screenprint", "risograph"]),
        ("拼贴", ["拼贴", "剪贴", "collage", "cut out"]),
        ("纸雕剪纸", ["剪纸", "纸雕", "纸艺", "paper cut", "papercraft", "paper sculpture", "kirigami"]),
        ("黏土毛毡", ["黏土", "毛毡", "软陶", "羊毛毡",
                  "clay", "polymer clay", "felt", "wool", "plasticine"]),
        ("布艺刺绣", ["布艺", "刺绣", "织物", "绒布", "fabric", "textile", "embroidery", "stitched", "quilt"]),
        ("陶瓷", ["陶瓷", "陶土", "釉", "ceramic", "porcelain", "pottery", "glaze"]),
        ("3D渲染", ["三维", "渲染", "建模", "3d", "cgi", "render", "blender", "octane", "isometric"]),
        ("摄影", ["摄影", "照片", "镜头", "胶片", "实拍", "航拍",
                "photograph", "photography", "photo", "camera", "lens", "film", "analog", "drone"]),
        ("数码矢量", ["矢量", "扁平", "数码", "像素", "vector", "digital", "pixel art", "flat design"]),
        ("综合材料", ["综合材料", "混合媒介", "混合材料", "拼合", "mixed media", "assemblage"]),
        ("壁画坦培拉", ["壁画", "坦培拉", "湿壁画", "fresco", "tempera", "mural"]),
    ],
    "palette": [
        ("黑白", ["黑白", "墨白", "灰度", "black and white", "monochrome", "grayscale", "ink only"]),
        ("单色", ["单色", "单一色", "同色系", "single color", "one color", "monochromatic"]),
        ("双色点缀", ["双色", "少量点色", "点色", "两色", "几抹色",
                  "two color", "spot color", "accent color", "limited palette", "duotone"]),
        ("低饱和", ["低饱和", "灰调", "莫兰迪", "素雅", "淡雅",
                 "muted", "desaturated", "subdued", "morandi", "dusty color"]),
        ("高饱和", ["高饱和", "浓烈", "鲜艳", "荧光", "霓虹", "撞色",
                 "vibrant", "saturated", "neon", "fluorescent", "vivid", "bold color"]),
        ("粉彩柔和", ["粉彩", "马卡龙", "淡彩", "柔和色", "奶油色", "浅粉",
                  "pastel", "macaron", "soft color", "cream color", "pale color"]),
        ("大地色", ["大地色", "土色", "暖褐", "沙色", "赭石", "棕调",
                 "earth tone", "terracotta", "ochre", "sand color", "brown tone", "kraft"]),
        ("暖调", ["暖调", "暖色", "橘调", "金调", "warm tone", "warm palette", "amber", "golden"]),
        ("冷调", ["冷调", "冷色", "蓝调", "青灰", "cool tone", "cool palette", "cyan", "blue gray"]),
        ("复古褪色", ["复古", "褪色", "做旧", "泛黄", "retro", "faded", "vintage", "sepia"]),
        ("明亮通透", ["明亮", "通透", "清透", "高调", "bright", "airy", "high key", "luminous"]),
    ],
    "density": [
        ("极简留白", ["极简", "留白", "空旷", "大量空白", "呼吸感", "稀疏",
                  "minimal", "negative space", "whitespace", "sparse", "empty space"]),
        ("繁密堆叠", ["繁复", "密集", "细密", "堆叠", "满构图", "元素丰富", "繁密",
                  "detailed", "dense", "busy", "intricate", "maximal", "knolling"]),
    ],
    "figure": [
        ("简笔符号", ["简笔", "符号化", "火柴人", "极简小人",
                  "stick figure", "simplified figure", "symbolic figure", "icon like"]),
        ("夸张变形", ["夸张", "变形", "头身", "比例夸张", "拉长", "圆润化", "q版",
                  "exaggerated", "distorted", "elongated", "big head", "chibi", "caricature"]),
        ("写实比例", ["写实", "真实比例", "解剖", "realistic proportion", "lifelike", "anatomically"]),
        ("拟人动物", ["拟人", "动物拟人", "萌宠", "动物角色",
                  "anthropomorphic", "animal character", "mascot", "creature"]),
        ("童稚儿童", ["儿童", "童稚", "孩童", "幼态", "childlike", "children", "kid", "naive"]),
        ("无人物", ["静物", "风景", "产品", "建筑", "空镜", "无人",
                 "still life", "landscape", "product shot", "architecture", "no people"]),
        ("群像", ["群像", "人群", "多人", "crowd", "group of people", "ensemble"]),
    ],
    "mood": [
        ("幽默", ["幽默", "搞笑", "诙谐", "吐槽", "喜剧", "冷幽默",
               "humorous", "funny", "comedic", "witty", "gag", "satirical"]),
        ("荒诞怪趣", ["荒诞", "怪诞", "怪趣", "超现实", "反常", "离奇", "诡异",
                  "absurd", "surreal", "bizarre", "weird", "quirky", "strange"]),
        ("童趣", ["童趣", "童话", "天真", "童真", "whimsical", "fairy tale", "playful", "childlike"]),
        ("治愈温柔", ["治愈", "温柔", "松弛", "柔软", "暖意", "安心",
                  "cozy", "gentle", "warm", "soothing", "tender", "healing"]),
        ("忧郁疏离", ["忧郁", "疏离", "孤独", "冷淡", "伤感", "寂寥",
                  "melancholy", "lonely", "moody", "somber"]),
        ("静谧", ["静谧", "安静", "宁静", "沉静", "平和", "calm", "serene", "tranquil", "quiet", "still"]),
        ("怀旧", ["怀旧", "年代感", "旧时光", "nostalgic", "nostalgia", "memory"]),
        ("浪漫", ["浪漫", "诗意", "梦幻", "唯美", "柔美", "romantic", "dreamy", "poetic", "ethereal"]),
        ("冷峻", ["冷峻", "冷静", "硬朗", "工业", "cold", "stark", "industrial", "austere", "brutalist"]),
        ("庄严宏大", ["庄严", "宏大", "史诗", "仪式感", "权威", "epic", "monumental", "solemn", "grand"]),
        ("活力", ["活力", "动感", "热烈", "欢快", "张扬", "energetic", "dynamic", "lively", "vibrant"]),
        ("优雅", ["优雅", "精致", "高级", "elegant", "refined", "sophisticated", "chic", "luxury"]),
    ],
    "use": [
        ("社媒封面", ["社媒", "封面", "小红书", "公众号", "题图",
                  "social media", "xiaohongshu", "cover art", "thumbnail", "post card"]),
        ("长图信息图", ["信息图", "长图", "图表", "数据可视", "科普图",
                   "infographic", "chart", "diagram", "data visualization", "explainer"]),
        ("绘本插画", ["绘本", "插图", "插画", "故事书",
                  "picture book", "storybook", "children book", "illustration"]),
        ("漫画分镜", ["漫画", "分镜", "条漫", "单格", "四格",
                  "comic", "manga", "storyboard", "comic panel", "comic strip"]),
        ("海报主视觉", ["海报", "主视觉", "宣传画", "poster", "key visual", "campaign"]),
        ("品牌IP", ["吉祥物", "标志", "mascot", "brand identity", "logo", "character design", "ip design"]),
        ("包装", ["包装", "瓶身", "标签设计", "packaging", "label design", "bottle design", "box design"]),
        ("大屏演示", ["大屏", "演示", "汇报", "可视化大屏",
                  "dashboard", "presentation", "slide design", "big screen"]),
        ("商业摄影", ["商业摄影", "广告", "产品摄影", "大片",
                  "commercial photography", "advertising", "editorial photo", "campaign photo"]),
        ("电商", ["电商", "商品图", "详情页", "主图",
                "ecommerce", "product shot", "packshot", "catalog shot"]),
    ],
}

KEEP = {"line": 2, "medium": 2, "palette": 2, "density": 1,
        "figure": 2, "mood": 2, "use": 2}

GROUP_PRIOR = {
    "FA": [("mood", "幽默", 3), ("medium", "墨水钢笔", 2), ("use", "漫画分镜", 1)],
    "FB": [("use", "绘本插画", 3), ("medium", "水彩", 2), ("mood", "童趣", 1)],
    "FC": [("line", "几何硬边", 2), ("medium", "数码矢量", 2), ("mood", "活力", 1)],
    "FD": [("line", "细线精准", 2), ("medium", "数码矢量", 1), ("use", "漫画分镜", 1)],
    "FE": [("line", "毛笔写意", 2), ("palette", "大地色", 1), ("medium", "墨水钢笔", 1)],
    "FF": [("medium", "黏土毛毡", 3), ("medium", "3D渲染", 2), ("mood", "童趣", 1)],
    "FG": [("medium", "数码矢量", 2), ("use", "漫画分镜", 2), ("palette", "高饱和", 1)],
    "FH": [("medium", "综合材料", 2), ("palette", "高饱和", 1), ("mood", "荒诞怪趣", 1)],
    "FI": [("medium", "摄影", 3), ("use", "商业摄影", 2), ("figure", "无人物", 1)],
}


def split_negative(text):
    parts = re.split(r"[；;。\n]+", text)
    neg, pos = [], []
    for p in parts:
        p = p.strip(" ，,")
        if not p:
            continue
        (neg if NEG_RE.search(p) else pos).append(p)
    return "；".join(pos), neg


FIGURE_NAME_HINT = ["figure", "character", "portrait", "people", "person", "woman", "man",
                    "girl", "boy", "kid", "child", "crowd", "self", "fashion", "model",
                    "editorial", "muse", "lady", "boy", "girl"]
SCENE_NAME_HINT = ["landscape", "still life", "product", "architecture", "interior",
                   "city", "aerial", "nature", "object", "food", "room"]


def apply_fallback(tags, name_l, media):
    if not tags["line"]:
        if media in ("摄影", "3D渲染", "黏土毛毡", "陶瓷", "布艺刺绣"):
            tags["line"] = ["无描边"]
        elif media in ("版画", "纸雕剪纸"):
            tags["line"] = ["版刻刀味"]
        else:
            tags["line"] = ["手绘线感"]
    if not tags["palette"]:
        tags["palette"] = ["中性色域"]
    if not tags["density"]:
        tags["density"] = "均衡适中"
    if not tags["figure"]:
        if any(k in name_l for k in FIGURE_NAME_HINT):
            tags["figure"] = ["人物主体"]
        elif any(k in name_l for k in SCENE_NAME_HINT):
            tags["figure"] = ["无人物"]
        else:
            tags["figure"] = ["未限定"]
    if not tags["mood"]:
        tags["mood"] = ["未限定"]
    if not tags["use"]:
        tags["use"] = ["未限定"]
    return tags


def tag_one(s):
    traits = s.get("traits", "") or ""
    name = s.get("generation_name", "") or ""
    ref = s.get("reference", "") or ""
    group = (s.get("number") or "")[:2]

    pos, neg = split_negative(traits)
    body = (pos or traits).lower()
    name_l = name.lower()
    ref_l = ref.lower()

    priors = {}
    for dim, label, w in GROUP_PRIOR.get(group, []):
        d = priors.setdefault(dim, {})
        d[label] = d.get(label, 0) + w

    tags, conf_hits = {}, 0
    for dim, items in DIMS.items():
        scores = dict(priors.get(dim, {}))
        for label, kws in items:
            c = 0
            for kw in kws:
                c += body.count(kw) * 2 + name_l.count(kw) + ref_l.count(kw)
            if c:
                scores[label] = scores.get(label, 0) + c
        ranked = sorted(scores.items(), key=lambda x: (-x[1], len(x[0])))
        picked = [k for k, v in ranked[:KEEP[dim]] if v > 0]
        tags[dim] = (picked[0] if picked else "") if dim == "density" else picked
        if picked:
            conf_hits += 1

    conf = round(conf_hits / len(DIMS), 2)
    media = tags["medium"][0] if tags["medium"] else ""
    tags = apply_fallback(tags, name_l, media)
    return {
        "tags": tags,
        "traits_pos": pos or traits,
        "negative": neg,
        "confidence": conf,
        "needs_review": conf < 0.72,
    }


def main():
    styles = json.load(open(SRC, encoding="utf-8"))
    out = []
    for s in styles:
        rec = dict(s)
        rec.update(tag_one(s))
        out.append(rec)

    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(out, open(os.path.join(OUT_DIR, "styles.tagged.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    ov = os.path.join(OUT_DIR, "tags.override.json")
    if not os.path.exists(ov):
        json.dump({}, open(ov, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    from collections import Counter
    print(f"styles: {len(out)}")
    for dim in DIMS:
        c = Counter()
        for r in out:
            v = r["tags"][dim]
            for x in ([v] if isinstance(v, str) else v):
                if x:
                    c[x] += 1
        empty = sum(1 for r in out if not r["tags"][dim])
        print(f"  {dim:8s} 未命中 {empty:3d} | " + "  ".join(f"{k}:{v}" for k, v in c.most_common(6)))
    print(f"needs_review: {sum(1 for r in out if r['needs_review'])}")
    print(f"有负向句: {sum(1 for r in out if r['negative'])}")


if __name__ == "__main__":
    main()
