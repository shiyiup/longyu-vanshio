# -*- coding: utf-8 -*-
"""二级分类细化：基于词条名称的语义规则，把六类视觉库从粗分组细分为多个语义组。

不改动原始 lark_items.json / font_items.json，只在打包产物 lark_dataset.js
上重写 cats[cat].groups 与每个 item.group。艺术(12组)与字体(4组)已足够细，保持不变。

规则格式：SPEC[cat] = [ (组名, 描述, [关键词...]), ... ]
匹配：按列表顺序，第一个命中即归类；末组关键词留空表示兜底。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'data', 'lark_dataset.js')

SPEC = {}

# ---------------- 光照 ----------------
SPEC['lighting'] = [
    ('光位与方向', '光从哪里来：逆光、侧光、顶光、轮廓光与关键照明。',
     ['逆光', '侧光', '顶光', '发丝光', '轮廓光', '定向光', '关键照明', '分体照明',
      'backlight', 'sidelight', 'side light', 'rim light', 'hair glow', 'directional',
      'key lighting', 'narrow light']),
    ('色温与色彩', '光的冷暖与颜色：冷光、暖光、红色光。',
     ['冷光', '暖光', '红色光', 'cold light', 'warm light', 'red light']),
    ('自然光与时段', '日光与一天中的时刻：阳光、晨光、夕阳、丁达尔、黄金时段。',
     ['阳光', '晨光', '夕阳', '自然光', '树荫', '窗光', '黄金时段', '丁达尔', '云隙',
      'sunlight', 'morning light', 'dusk', 'natural light', 'tree shadow', 'dappled',
      'golden hour']),
    ('人造光与灯具', '灯具与火光：灯光、烛光、荧光棒、紫外线、面板灯。',
     ['灯光', '实用灯', '白织灯', '白炽灯', '紫外线', '面板灯', '球形灯', '荧光棒',
      '火光', '烛光', '烛', '熔岩', '灯泡', '灯',
      'firelight', 'candlelight', 'glow-stick', 'glow stick', 'practical', 'panel light',
      'ultraviolet', 'bulb']),
    ('场景与氛围光', '特定场景的光：电影、夜店、舞台、水底、赛博朋克。',
     ['电影照明', '氛围感', '情绪照明', '戏剧光', '夜总会', '音乐会', '赛博朋克',
      '水底', '室内照明', '室外照明', '明暗分明',
      'cinematic', 'atmospheric', 'moody', 'nightclub', 'underwater', 'indoor',
      'outdoor', 'concert', 'dramatic', 'high contrast']),
    ('光质与强度', '光的软硬与明暗基调：强光、柔光、高调、暗调。', []),
]

# ---------------- 镜头 ----------------
SPEC['lens'] = [
    ('清晰度与画质', '细节强化与写实度：超细节、1080P、照片感、后期处理。',
     ['细节', '超真实', '1080p', '照相写实', '逼真', '摄影感', '后期处理', '超细节',
      'high detail', 'detailed', 'super detailed', 'very detailed', 'photorealistic',
      'realistic', 'photography', 'post processing']),
    ('渲染引擎与质感', '3D 渲染器与材质：Blender、C4D、Zbrush、建筑/室内渲染。',
     ['渲染', '建筑', '室内', 'blender', 'zbrush', '3d rendering', 'c4d', 'cinema 4d',
      'oc renderer', 'quixel', 'megascans', 'architectural', 'interior']),
    ('景别与画幅', '取景范围：特写、半身、全身、中景、远景、群体镜头。',
     ['胸部以上', '四分之三侧', '侧身像', '焦点构图', '胸像', '半身像', '特写', '头像',
      '中景', '近景', '中长焦', '脸部特写', '全景镜头', '全身像', '远景',
      '双人镜头', '三人镜头', '群体镜头', '大头照',
      'chest shot', 'half-length', 'head shot', 'face shot', 'full body', 'medium shot',
      'close-up', '2 shot', '3 shot', 'group shot', 'follow camera']),
    ('机位与视角', '拍摄角度：正面、背面、俯拍、第一人称、鱼眼、航拍。',
     ['正面', '背面', '平铺俯拍', '第一人称', '鱼眼', '窥视孔', '航拍', 'dutch angle',
      'front', 'side view', 'back view', 'three-quarter view', 'profile', 'overhead',
      'first-person', 'fisheye', 'peephole', 'shot by dslr', 'dslr', 'back']),
    ('构图法则', '画面组织方式：对称、中心、三分、引导线、极简构图。',
     ['构图', '中心', '对称', '非对称', '孤立', '消失点', '三角形', '左重', '右重',
      '水平线', '并列', '重复', '拼贴', '焦点',
      'composition', 'centered', 'symmetrical', 'focal point', 'one-point',
      'vanishing point', 'right heavy', 'left heavy', 'balanced', 'isolation',
      'repeat', 'collage', 'angle']),
    ('光学与景深', '焦距与光学特性：长焦、标准镜头、放大镜视角、前后景虚化。',
     ['长焦', '标准镜头', '放大镜', '虚化', '景深',
      'normal lens', 'foreground bokeh', 'bokeh', 'telephoto']),
]

# ---------------- 摄影 ----------------
摄影名家 = ['王家卫', '徐克', '伍迪', '北野武', '韦斯', '赛尔乔', '蒂姆', '马丁',
           '大卫', '查理', '拉吉库马尔', '小津', '迈克尔', '斯坦利', '英宠',
           'wong kar-wai', 'wes anderson', 'woody allen', 'frank darabont',
           'lilly wachowski', 'tim burton', 'martin scorsese', 'david cronenberg',
           'john howard carpenter', 'takashi shimizu', 'james wan', 'steve mccurry',
           'diane arbus', 'rajkumar hirani', 'yasujiro ozu', 'sergio leone',
           'bong joon ho', '作品']
SPEC['photography'] = [
    ('摄影名家', '以摄影大师与导演的视觉签名作为风格锚点。', 摄影名家),
    ('景深与曝光', '清晰度与曝光控制：景深、深焦、光圈、长短曝光。',
     ['景深', '曝光', '深焦', '光圈', 'dof', 'f/', 'normal dof']),
    ('镜头与成像', '镜头与成像缺陷：模糊、锐化、暗角、眩光、红外、多重曝光。',
     ['动态模糊', '模糊', '锐化', '暗角', '取景器', '定焦镜头', 'lens flare',
      'motion blur', 'blurred', 'multiple exposure', 'infrared', 'radiographic',
      'viewfinder', 'prime lens']),
    ('胶片与相机', '胶片型号与相机品牌：电影胶卷、黑白、富士、柯达、佳能。',
     ['胶卷', '胶片', '电影', '黑白', '富士', '柯达', '佳能', '相机', 'lomography', 'film', 'daguerreotype',
      'cyanotype', 'fujifilm', 'fuji pro', 'kodak', 'canon', 'sony', 'leica',
      'pro 800', 'r6',
      '8mm', '35mm', '65mm', '16毫米', '65毫米', 'vintage sepia', 'film grain']),
    ('题材与流派', '拍摄题材：街拍、商业、纪实、人文、战地、无人机。',
     ['街拍', '商业摄影', '纪实', '人文', '战地', '无人机', '产品摄影',
      'street photography', 'product photography', 'documentary', 'battlefield']),
    ('光绘与特效', '特殊成像手法：光绘、红外热成像、X 光。',
     ['光绘', '热成像', 'x光', 'x-ray']),
    ('通用摄影感', '通用照片质感与写实词汇。', []),
]

# ---------------- 设计 ----------------
设计名家 = ['草间弥生', '威廉莫里斯', '约瑟夫', '贝聿铭', '作品',
            'zaha hadid', 'william morris', 'rene lalique', 'mies van der rohe',
            'ettore sottsass', 'ron arad', 'fortunato depero', 'malevich',
            'yayoi kusama', 'keith haring', 'schwitters', 'brockmann']
SPEC['design'] = [
    ('设计名家', '以设计师署名的可复用视觉语言。', 设计名家),
    ('建筑流派', '建筑风格与流派：哥特、巴洛克、拜占庭、解构、有机主义。',
     ['建筑', '景观', '有机主义', '解构主义', '田园风', '木屋', '折衷', '洛可可',
      '巴洛克', '哥特式', '拜占庭', '埃及', '罗马', '文艺复兴', '希腊', '巴西利卡',
      '女像柱', 'beaux arts', 'architect', 'landscape design', 'organicism', 'rustic',
      'eclecticism', 'barocco', 'basilica', 'caryatid', 'renaissance']),
    ('设计门类', '设计品类与形式：LOGO、珠宝、家具、平面。',
     ['设计', 'design', 'logo', 'jewelry', 'memphis', 'graphic']),
]

# ---------------- 材料 ----------------
SPEC['material'] = [
    ('绘画与版画', '绘画媒介与版画技法：水墨、油画、素描、木刻、壁画。',
     ['壁画', '瓶画', '泼墨', '水彩', '水墨', '工笔', '民俗画', '山水', '写意',
      '素描', '铅笔画', '油画', '彩铅', '漫画', '点状', '剪影', '涂鸦', '版画',
      '木刻', '雕版', '烙画', '单色印刷', '粗线条', '细线条', '炭笔', '刮刀',
      '手绘图案', '手稿', '速写', '涂写', '解剖图', '硬边抽象', '彩蛋画', '圆珠笔',
      '签字笔', '墨水', '网', '克莱因蓝', 'watercolor', 'ink', 'pencil', 'oil painting',
      'sketch', 'comic', 'woodcut', 'block printing', 'drypoint', 'graphite', 'pastel',
      'tempera', 'acrylic painting', 'animation', 'design draft', 'mural', 'scribble',
      'drawing', 'manga']),
    ('雕塑与雕刻', '立体造型工艺：木雕、冰雕、石膏像、根雕。',
     ['雕塑', '木雕', '冰雕', '根雕', '雕像', '浮雕', 'breadshape', 'carving',
      'sculpture', 'figurine', 'sofu']),
    ('纸张与纸艺', '纸与纸艺：瓦楞纸、剪纸、折纸、衍纸、蓝图。',
     ['纸', '剪纸', '折纸', '衍纸', '浮雕', '蓝图', 'volum', 'cardboard', 'corrugated',
      'origami', 'quilling', 'papercut', 'blueprint', 'paper']),
    ('织物与纤维', '天然与人造纤维：皮革、羊毛、棉麻、钩针、刺绣。',
     ['皮毛', '皮草', '马海毛', '羊毛', '毡', '兽皮', '棉', '纱线', '钩针', '十字绣',
      '刺绣', '拼布', '毛绒', '黄麻', '藤条', '树皮', '亚麻', '帆布', '麻布',
      'felt', 'mohair', 'fur', 'cotton', 'crochet', 'needlepoint', 'wool', 'sackcloth',
      'jute', 'sisal', 'rattan', 'bark', 'plush', 'cross stitch', '牛皮', '皮革']),
    ('陶瓷与玻璃', '陶瓷、釉彩与玻璃：瓷器、赤陶、磨砂玻璃。',
     ['瓷', '陶', '釉', '玻璃', '赤陶', '素烧', 'porcelain', 'terracotta', 'terra cotta', 'ceramic',
      'enamel', 'glass']),
    ('宝石与矿石', '宝石与矿物：琥珀、玉石、翡翠、黑曜石、矿物。',
     ['琥珀', '黑曜', '石英', '玉石', '孔雀石', '翡翠', '祖母绿', '绿松石', '软玉',
      '象牙', '蓝宝石', '玳瑁', '珍珠', '石榴石', '矿石', '矿物', '玉石', '水晶',
      'garnet', 'sapphire', 'jade', 'nephrite', 'mineral', 'quartz', 'dolomite',
      'flint', 'pearl', 'amber', 'obsidian', 'ivory', 'coral']),
    ('金属与合金', '金属与合金：黄金、银、铜、不锈钢、生锈金属。',
     ['金属', '黄金', '纯银', '铜', '青铜', '黄铜', '铁锈', '生锈', '玫瑰金', '不锈钢',
      '铝', '锌', '镍', '锡', '钛', '钢', '箔', '金', '银',
      'gold', 'silver', 'copper', 'brass', 'bronze', 'rust', 'titanium', 'steel',
      'metallic', 'foil', 'rusted metal', 'metallic', 'lvory', 'ivory', 'tin', 'zinc']),
    ('木材与竹藤', '木材与木质：核桃木、乌木、松木、软木。',
     ['木', '竹', '藤', '松', '杉', '桦', '冷杉', '软木', '核桃', '乌木', '樱桃',
      '云杉', '柏',
      'wood', 'pine', 'walnut', 'cherry', 'cryptomeria', 'picea', 'cork']),
    ('石材与混凝土', '石材与硬质建材：大理石、砂岩、混凝土、砖石。',
     ['石', '大理石', '石灰岩', '砂岩', '燧石', '鹅卵石', '混凝土', '玄武岩', '石膏',
      '煤炭', '砖', '岩', '灰泥',
      'marble', 'limestone', 'sandstone', 'stone', 'rock', 'concrete', 'basalt',
      'plaster', 'coal', 'brick', 'cobble', 'bedrock', 'stucco', 'dolomite', 'flint']),
    ('塑料与工业材料', '工业与合成材料：亚克力、PVC、碳纤维、泡沫、3D 打印。',
     ['工业材料', '聚酯', '聚苯乙烯', '泡沫', '塑料', '亚克力', 'pvc', '碳纤维', '橡胶',
      '史莱姆', '乙烯基', '光', '电',
      'plastic', 'acrylic', 'carbon fiber', 'industrial materials', 'foam',
      'styrofoam', 'polystyrene', 'vinyl', 'rubber', 'slime', 'polyester',
      'fiber optical', 'natural materials']),
    ('食物与有机物', '食物及有机材料：蜂蜡、黄油、岩浆、软糖、凝胶。',
     ['棉花糖', '岩浆', '火', '黄油', '蜂蜡', '蜡', '橡皮泥', '软糖', '果冻', '沙',
      '泥', '水', '冰', '阿拉伯胶', '面包',
      'butter', 'wax', 'jelly', 'gummy', 'candy', 'magma', 'fire', 'sand', 'mud',
      'ice', 'water', 'clay', 'plasticine', 'bread', 'gum']),
    ('3D 与微缩', '数字建模与微缩实体：3D 建模、手办、微缩景观。',
     ['3d建模', '微缩景观', '手办', '3d打印', '多维剪纸', '折纸艺术（三维）',
      '3d papercut', 'miniature', '3d modelling', '3d model', 'soft vinyl']),
    ('印刷与载体', '印刷与承印物：印在布料、瓷砖、墙纸上。',
     ['印在', '印刷', 'printed on', 'printed', 'wallpaper']),
    ('其他材料', '未归入上述类别的材料与工艺。', []),
]

# ---------------- 色彩 ----------------
SPEC['color'] = [
    ('国风色彩', '传统颜料与器物色：朱砂、敦煌、唐卡、青花、云锦。',
     ['朱砂', '朱红', '胭脂', '枫叶红', '丹霞', '赤金', '宝蓝', '青花', '湖蓝',
      '孔雀蓝', '翠绿', '墨绿', '砖红', '黄绿', '明黄', '米釉', '石墨色', '云锦',
      '敦煌', '唐卡', '漆器', '藕荷', 'traditional', 'vermilion', 'maple red',
      'crimson', 'gilded', 'indigo', 'ultramarine', 'royal blue', 'emerald',
      'dark green', 'peacock blue', 'bright yellow', 'dunhuang', 'thangka',
      'lacquerware', 'brocade', 'tang sancai', 'red sandstone']),
    ('暖色系', '红橙黄棕：暖色、棕色、金色、琥珀、珊瑚。',
     ['暖', '棕', '金', '琥珀', '橙', '红', '珊瑚', '枫叶', '朱', '胭脂', '米色',
      '象牙', '卡其', '大地',
      'warm', 'brown', 'gold', 'amber', 'orange', 'coral', 'maple', 'vermilion',
      'crimson', 'beige', 'ivory', 'khaki', 'earth tone', 'luxurious']),
    ('冷色系', '蓝绿紫：冷色、水晶蓝、宝蓝、墨绿、孔雀蓝。',
     ['冷', '蓝', '绿', '青', '紫', '丹宁', '靛',
      'cold', 'blue', 'green', 'cyan', 'lavender', 'indigo', 'ultramarine',
      'royal blue', 'emerald', 'peacock', 'dark cyan']),
    ('中性色与无色', '黑白灰与低饱和：石墨黑、黑白灰、性冷淡、粉灰。',
     ['黑', '白', '灰', '石墨', '性冷淡', '粉灰', '双色', '无色',
      'black', 'white', 'graphite', 'duotone', 'monochrome', 'grey', 'gray']),
    ('粉紫与柔和色', '粉调与马卡龙：玫瑰金、柔和粉、粉白、糖果色。',
     ['粉', '玫瑰', '柔和', '洛可可', '马卡龙', '糖果', '柔和色',
      'pink', 'rose', 'pastel', 'candy', 'soft', 'rococo']),
    ('色调与对比', '色彩属性：高饱和、高对比、暗调、亮调、复古、色调统一。',
     ['饱和', '对比', '暗调', '亮调', '复古', '统一', '原色', '色调', '中饱和',
      '高对比', '中对比', '低饱和', '戏剧性', '自然绿', '柠檬黄',
      'saturation', 'contrast', 'dark tone', 'bright', 'vintage', 'color harmony',
      'low saturation', 'high contrast', 'medium contrast']),
    ('风格配色', '成体系配色：富士、波普、孟菲斯、蒙德里安、双色。',
     ['富士', '波普', '孟菲斯', '蒙德里安', '风格',
      'fuji', 'pop art', 'memphis', 'mondrian']),
]


def load():
    s = open(P, encoding='utf-8').read().strip()
    prefix = 'window.__LARK__ = '
    assert s.startswith(prefix) and s.endswith(';'), 'unexpected lark_dataset.js format'
    return json.loads(s[len(prefix):-1])


def save(data):
    js = 'window.__LARK__ = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open(P, 'w', encoding='utf-8').write(js)


def classify(name, spec):
    low = name.lower()
    for gname, _desc, kws in spec:
        for kw in kws:
            if kw.lower() in low:
                return gname
    return spec[-1][0]  # 兜底


def main():
    data = load()
    for cat, spec in SPEC.items():
        if cat not in data['cats']:
            print('skip missing', cat)
            continue
        c = data['cats'][cat]
        for it in c['items']:
            it['group'] = classify(it['name'], spec)
        counts = Counter(it['group'] for it in c['items'])
        order = [g[0] for g in spec]
        descs = {g[0]: g[1] for g in spec}
        c['groups'] = [
            {'id': n, 'name': n, 'desc': descs[n]}
            for n in order if counts.get(n, 0) > 0
        ]
        print(f'{cat:12s} {len(c["items"]):4d} items / {len(c["groups"]):2d} groups')
        for g in c['groups']:
            print(f'    {g["name"]:14s} {counts[g["name"]]}')
    save(data)
    print('saved', P, round(os.path.getsize(P) / 1024), 'KB')


if __name__ == '__main__':
    main()
