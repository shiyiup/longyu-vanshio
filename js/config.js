/* 全站分类定义。首页卡片、占位页、面包屑都读这里，避免多处硬编码。 */
(function () {
  const ICONS = {
    handdraw: '<path d="M4 20l4.6-1.1L19 8.5a2.1 2.1 0 0 0-3-3L5.6 15.9 4 20Z"/><path d="m14.5 6.5 3 3"/><path d="M4 20l4-1"/>',
    material: '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 16 9 5 9-5"/>',
    photography: '<rect x="3" y="7" width="18" height="13" rx="2.5"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8.5 7 10 4.5h4L15.5 7"/>',
    design: '<rect x="3" y="3" width="8" height="8" rx="1.6"/><circle cx="17" cy="7" r="4"/><rect x="3" y="15" width="18" height="5" rx="1.6"/>',
    art: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m6.5 16 3.6-4.6 3 3 2.2-2.4 2.2 4"/><circle cx="9" cy="8.5" r="1.1"/>',
    lighting: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    lens: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.8"/><path d="M12 3v2M21 12h-2M12 21v-2M3 12h2"/>',
    font: '<path d="M5 6V4h14v2"/><path d="M12 4v16M9 20h6"/><path d="M3 20h5M16 20h5"/>',
    color: '<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 0 0 18"/><circle cx="8" cy="9" r="1.2" fill="currentColor" stroke="none"/><circle cx="7" cy="14" r="1.2" fill="currentColor" stroke="none"/>'
  };

  window.__CATS__ = [
    {
      id: 'handdraw', no: '01', zh: '手绘风格', en: 'Hand-drawn Style',
      icon: ICONS.handdraw, href: 'handdraw.html', status: 'ready',
      tint: '#7C3AED',
      summary: '367 种画风 · 170 种图型 · 36 色 · 16 影调',
      detail: '把“感觉”拆成可复制的线条、媒介、色彩和构图语言。'
    },
    {
      id: 'material', no: '02', zh: '材料', en: 'Material & Texture',
      icon: ICONS.material, href: 'material.html', status: 'ready',
      tint: '#D4A373',
      summary: '299 个词条 · 天然与人造材料的质感语言',
      detail: '从黄麻、瓦楞纸到金属琥珀，把材质写成可复制的提示词。',
      planned: ['纸张与纸板', '织物与纤维', '金属与玻璃', '木材与石材', '液体与烟雾', '表面做旧']
    },
    {
      id: 'photography', no: '03', zh: '摄影', en: 'Photography',
      icon: ICONS.photography, href: 'photography.html', status: 'ready',
      tint: '#60A5FA',
      summary: '95 个词条 · 电影感与摄影名家',
      detail: '胶片、机位与摄影师的视觉签名，直接叠加到你的画面。',
      planned: ['人像与姿态', '风光与空间', '静物与产品', '建筑与几何', '纪实叙事', '布光与影调']
    },
    {
      id: 'design', no: '04', zh: '设计', en: 'Design',
      icon: ICONS.design, href: 'design.html', status: 'ready',
      tint: '#34D399',
      summary: '46 个词条 · 设计风格与名家',
      detail: '从包豪斯到孟菲斯，把设计流派的规则抽成提示词。',
      planned: ['海报与版式', '界面与组件', '包装与物料', '品牌与标识', '字体与字重', '动效与节奏']
    },
    {
      id: 'art', no: '05', zh: '艺术', en: 'Art & Movements',
      icon: ICONS.art, href: 'art.html', status: 'ready',
      tint: '#F472B6',
      summary: '531 个词条 · 艺术史、潮流与国风',
      detail: '覆盖艺术史流派、潮流艺术与国风母题的最大一个库。',
      planned: ['绘画与笔触', '雕塑与体块', '装置与空间', '版画与拓印', '现当代流派', '民间与工艺']
    },
    {
      id: 'lighting', no: '06', zh: '光照', en: 'Lighting',
      icon: ICONS.lighting, href: 'lighting.html', status: 'ready',
      tint: '#FBBF24',
      summary: '79 个词条 · 光的方向、硬度与色温',
      detail: '从强光柔光到晨光霓虹，给画面定一层光的情绪。',
      planned: ['自然光与时段', '影棚布光', '逆光与轮廓', '硬光与柔光', '霓虹与氛围', '阴影与留黑']
    },
    {
      id: 'lens', no: '07', zh: '镜头', en: 'Lens & Framing',
      icon: ICONS.lens, href: 'lens.html', status: 'ready',
      tint: '#818CF8',
      summary: '105 个词条 · 景别、机位与构图',
      detail: '焦距、视角、景深与画质强化，控制画面怎么被看见。',
      planned: ['广角与畸变', '标准与长焦', '景深与虚化', '俯仰机位', '特写与微距', '运动与快门']
    },
    {
      id: 'font', no: '08', zh: '字体', en: 'Typography',
      icon: ICONS.font, href: 'font.html', status: 'ready',
      tint: '#2DD4BF',
      summary: '39 个词条 · 中英文字体的字形语言',
      detail: '宋体、黑体、书法到 Didot、Helvetica，标本图配可复制提示词。'
    },
    {
      id: 'color', no: '09', zh: '色彩', en: 'Color Systems',
      icon: ICONS.color, href: 'color.html', status: 'ready',
      tint: '#FB7185',
      summary: '131 个词条 · 色调与国风色彩',
      detail: '从暖棕色系到传统国风色，把配色直接写进提示词。',
      planned: ['色相与色环', '明度与纯度', '单色与邻近', '对比与互补', '地域与时代', '色彩情绪']
    }
  ];

  window.__CAT_BY_ID__ = Object.fromEntries(window.__CATS__.map(c => [c.id, c]));
})();
