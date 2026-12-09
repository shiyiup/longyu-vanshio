# 万象集 VANSHIO · 实施计划

## 定位

自用优先、公开可扩展的视觉资产站点。顶层九大类：手绘风格 / 材料 / 摄影 / 设计 / 艺术 / 光照 / 镜头 / 字体 / 色彩。每个大类都是独立视觉库，左侧固定子画廊菜单，右侧全量内容，点菜单平滑滚动到对应分区，详情一键复制提示词。「手绘风格」来自开源库；材料/摄影/设计/艺术/光照/镜头/色彩来自飞书《即梦图片2.1提示词手册》；「字体」来自另一份飞书《即梦图片提示词手册 · 响应词典》「设计 / 字体」章节。

## 目录

```
source/        原库快照（references + 图片），只读基线，避免上游升级打崩站点
build/         数据管线：01 快照 / 02 打标 / 03 取色 / 04 压图 / 05 合成 / 06 体检 / 07 生成类目页
              08 飞书文档解析 / 09 飞书图片批量下载压缩 / 10 自建字体标本（已弃用）/ 11 合成 lark_dataset.js / 12 飞书字体词条解析下载
data/          dataset.js（手绘库）+ lark_dataset.js（八类+字体）；前端直读，避过 file:// 的 fetch 限制
assets/        styles/layouts/colors/tones 两档 webp + lark/（飞书 1286 张）+ fonts/lark/（字体 18 张效果图）
index.html     首页：九大分类入口（画册式编排）
handdraw.html  手绘风格库：左侧子画廊菜单 + 右侧四个分区 + 详情抽屉
八个类目页 material/photography/design/art/lighting/lens/font/color.html 全部已落地
css/app.css    全站样式
js/config.js   九大分类定义
js/home.js     首页渲染
js/handdraw.js 手绘库渲染、滚动联动、搜索、提示词复制
js/lib.js      八个类目库的通用渲染（菜单/搜索/详情/复制）
docs/          P0 数据体检报告、本计划
```

## 已完成（P0 + 站点骨架）

- 数据管线可重跑：`python build/02_tag.py && python build/03_color.py && python build/04_image.py && python build/05_bundle.py`
- 站点骨架：首页九大入口（手绘风格 / 材料 / 摄影 / 设计 / 艺术 / 光照 / 镜头 / 字体 / 色彩）+ 手绘风格库左右分栏 + 八个类目页全部落地
- 首页改为海报 + 画册式索引：三图拼贴主视觉、12 列不对称编排（手绘跨两行大跨页、其余大小错落）、大编号水印、印刷式来源条；页脚来源标注明确只归属「手绘风格」，其余类目标注为筹备中且不套用该署名
- 全站字体与字号统一：中英同一字体栈（PingFang SC / Microsoft YaHei / Inter），正文 14px、辅助 12px、标题 16px+；九个类目入口按新的画册网格重排
- 手绘库四个分区全部落地：风格 367 / 图形 170 / 色彩 36 / 影调 16；左侧菜单点击平滑滚动，滚动时高亮自动跟随
- 全库搜索（跨四个画廊）、风格用途筛选、分区直达 `handdraw.html?scroll=sec-colors`、详情深链 `#FA-001`
- 修复排版图 146 张裂图：JSON 分类名单数、图片目录名复数，`build/05_bundle.py` 已按磁盘实际目录生成路径
- 367 风格 7 维标签（线条/媒介/色彩/密度/人物/情绪/用途）+ 负向句剥离 + 兜底标签
- 36 主题色 HEX / HSL / 明暗 5 阶（曝光补偿后的屏显还原值）
- 两档 webp：风格缩略图平均 16 KB，assets 合计 35 MB
- 画廊：搜索（编号/作者/名/标签）、分组浏览、用途筛选、懒加载
- 详情：大图、标签、原文、已剔除负向句、四套提示词一键复制（GPT Image 2 中英 / MJ / 即梦）
- 图形详情：中英模板正文复制；色彩详情：HEX / HSL / 五级阶调 + 复制；影调详情：中英说明 + 提示词
- 八个飞书类目 + 字体类目全部落地：`js/lib.js` 通用渲染器（左侧分组菜单滚动联动、全库搜索、详情抽屉、提示词一键复制），数据来自 `data/lark_dataset.js`
- **品牌视觉改版（万象集 VANSHIO）**：站点更名为「万象集 VANSHIO」（品牌栏、标题、页脚、九个类目页全部统一）；全站从深色主题改为品牌浅色主题——宣纸白 `#F5F3EE` 底、墨色 `#242522` 字、朱砂红 `#B94A3B` 强调、石灰 `#D8D3C8` 分割；辅助色松绿/藏蓝/沙金/灰紫/陶土按类目分配。首页 banner 用内联 SVG 几何拼贴（米黄底 + 朱红圆 + 卡其方 + 黑色半圆，取自品牌视觉参考图），类目卡片预览图改为右侧局部露出 + 宣纸白渐变压罩，避免浅底浅字。
- **字体类目重建**：改用真实数据替换此前自建标本图——`build/12_font_lark.py` 自动拉取第二份飞书文档《响应词典》，解析「设计/字体」18 条词条（哥特体、像素字体、毛笔书法体等），下载真实效果图，分 4 组（西文字体/中文字体/字形造型/质感特效）。来源标注更新，与 2.1 手册区分。

**数据管线（飞书八类）**：飞书连接器用 `lark-cli docs +fetch --doc <wiki链接> --doc-format markdown --as user` 拿到全文（147K 字符）；`build/08_lark_parse.py` 按 h1/h2 章节切成 8 类、提取每个 `<grid>` 里的图片 alt 作为风格词、章节 `> Prompt:` 作为示例句，共 1286 条；`build/09_lark_images.py` 用 `lark-cli docs +media-preview` 批量下载 1286 张图（注意：`+media-download` 无导出权限，必须用 `+media-preview`），并发 12、约 20 分钟，压成 480px webp 存 `assets/lark/`（32 MB）；`build/12_font_lark.py` 自包含拉取飞书《响应词典》，解析「设计/字体」18 条词条并下载效果图存 `assets/fonts/lark/`；`build/11_lark_bundle.py` 合成前端 `data/lark_dataset.js`（209 KB）。

**素材说明**：`data/_lark_doc.json` 是飞书原文快照，`data/lark_items.json` 是解析后的结构化数据，`data/_lark_tmp/` 是下载中间原图（约 367 MB，可安全删除，站点不依赖）。重跑顺序：08 → 09 →（10 已弃用）→ 12 → 11 → 07。

## 待办

### 下一步

- 飞书八类已落地：通过 lark-cli 读取《即梦图片2.1提示词手册》，解析 1286 个词条（材料299 / 摄影95 / 设计46 / 艺术531 / 光照79 / 镜头105 / 色彩131），批量下载并压缩 1286 张效果图为 480px webp；每类沿用「左侧子画廊 + 右侧分区 + 详情复制」外壳
- 文档链接：https://bytedance.larkoffice.com/wiki/XL36w8sNkizafOklaLUckBWynQd（需飞书连接器授权）
- 索引体积优化：dataset.js 拆成 styles/layouts 两个懒加载文件
- 标签精修：把 309 条兜底标签压到 50 条以内（`data/tags.override.json`）
- 色彩反查：点色卡反查适配风格（数据结构已具备，界面未接）

### P2

- 组合器：风格 × 色彩 × 版式 × 主题 → 实时拼装完整提示词
- 收藏与项目（localStorage），最近使用记录
- 标签复核工具：把 `data/tags.override.json` 变成可点选的修正面板

### P3

- 学习路径：从「为什么这张好看」拆解构图与笔触
- 反向检索：按任务（小红书封面 / 长文插图 / 大屏 / PPT）推风格
- 公开版合规层：艺术家名降级展示 + 免责声明 + 署名页

## 数据契约

`data/dataset.js` → `window.__VL__ = { meta, groups, styles, layouts, colors, tones }`

```js
style = { id, group, ref, name, traits, traitsPos, negative[], tags{7维}, review, img{thumb,card,w,h} }
```

手工修正入口：

- `data/tags.override.json`：`{ "FA-001": { "tags": {...} } }`，重跑管线不会被覆盖
- `data/colors.override.json`：`{ "C-19": "#E4003A" }`

## 署名与来源（按类目独立标注）

- **手绘风格**：[handraw-style](https://github.com/yang0/handraw-style)，作者 yang0，MIT License（含署名要求）
- **材料 / 摄影 / 设计 / 艺术 / 光照 / 镜头 / 色彩**：《即梦图片 2.1 模型 · 提示词手册》（飞书公开文档），仅作个人学习索引；每个库页脚单独标注
- **字体**：《即梦图片提示词手册 · 响应词典》（飞书公开文档）「设计 / 字体」章节，18 条真实字体词条与效果图，与 2.1 手册为不同文档

三类来源在首页页脚分三行标注，各库页脚只标本类，互不混用。
