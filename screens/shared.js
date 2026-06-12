(function () {
  const STAGE_W = 1672;
  const STAGE_H = 941;
  const palette = ['#36e0ff', '#ffd24a', '#64f2a3', '#ff7b5f', '#8d7bff'];
  const screens = [
    { id: '03', title: '区域生产交易指数', href: '03-区域生产交易指数.html' },
    { id: '04', title: '品类品种指数', href: '04-品类品种指数.html' },
    { id: '05', title: '全国运输一张网', href: '05-全国运输一张网.html' },
    { id: '06', title: '五大交易中心一张网', href: '06-五大交易中心一张网.html' },
    { id: '07', title: '大湾区产供销趋势', href: '07-大湾区产供销趋势.html' },
    { id: '08', title: '蛋业景气预警', href: '08-蛋业景气预警.html' },
    { id: '09', title: '质量安全与品牌价值', href: '09-质量安全与品牌价值.html' },
    { id: '10', title: '数据要素运营', href: '10-数据要素运营.html' }
  ];

  let drawerChart = null;

  function fitStage() {
    const scale = Math.min(window.innerWidth / STAGE_W, window.innerHeight / STAGE_H);
    document.documentElement.style.setProperty('--scale', scale.toFixed(5));
  }

  function el(tag, attrs = {}, children = []) {
    const node = document.createElement(tag);
    Object.entries(attrs).forEach(([key, value]) => {
      if (key === 'class') node.className = value;
      else if (key === 'text') node.textContent = value;
      else node.setAttribute(key, value);
    });
    children.forEach((child) => node.appendChild(child));
    return node;
  }

  function svgEl(tag, attrs = {}) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
    return node;
  }

  function showToast(text) {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = text;
    toast.classList.add('is-show');
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => toast.classList.remove('is-show'), 1600);
  }

  function buildSwitcher(config) {
    const box = document.getElementById('screenSwitcher');
    if (!box) return;
    box.innerHTML = '';
    box.appendChild(el('div', { class: 'switcher-title', text: '主题屏快速切换' }));
    screens.forEach((screen) => {
      const link = el('a', {
        class: `screen-link ${screen.id === config.id ? 'is-current' : ''}`,
        href: screen.href,
        title: screen.title
      }, [
        el('b', { text: screen.id }),
        el('span', { text: screen.title })
      ]);
      box.appendChild(link);
    });
  }

  function renderFlows(config) {
    const svg = document.getElementById('demoFlowLayer');
    if (!svg) return;
    svg.innerHTML = '';
    (config.flows || []).forEach((flow) => {
      const path = svgEl('path', {
        class: flow.type || 'main',
        d: `M${flow.from[0]} ${flow.from[1]} Q${flow.ctrl[0]} ${flow.ctrl[1]} ${flow.to[0]} ${flow.to[1]}`,
        style: `animation-delay:${flow.delay || 0}s`
      });
      svg.appendChild(path);
    });
  }

  function buildHotspots(config) {
    const layer = document.getElementById('hotspotLayer');
    if (!layer) return;
    layer.innerHTML = '';
    (config.hotspots || []).forEach((spot, index) => {
      const btn = el('button', {
        class: 'hotspot',
        type: 'button',
        'aria-label': spot.title
      });
      btn.style.left = `${spot.x}%`;
      btn.style.top = `${spot.y}%`;
      btn.style.width = `${spot.w}%`;
      btn.style.height = `${spot.h}%`;
      btn.addEventListener('click', () => {
        document.querySelectorAll('.hotspot.is-active').forEach((item) => item.classList.remove('is-active'));
        btn.classList.add('is-active');
        openDrawer(config, spot);
      });
      btn.addEventListener('mouseenter', () => showToast(`${config.id} · ${spot.title}`));
      if (index === 0) btn.classList.add('is-active');
      layer.appendChild(btn);
    });
  }

  function openDrawer(config, spot) {
    const drawer = document.getElementById('detailDrawer');
    if (!drawer) return;
    drawer.querySelector('.drawer-kicker').textContent = `${config.id} / ${config.title}`;
    drawer.querySelector('.drawer-title').textContent = spot.title;

    const metricGrid = drawer.querySelector('.metric-grid');
    metricGrid.innerHTML = '';
    (spot.metrics || config.metrics || []).slice(0, 3).forEach((metric) => {
      metricGrid.appendChild(el('div', { class: 'metric' }, [
        el('span', { text: metric.label }),
        el('strong', { text: metric.value })
      ]));
    });

    const list = drawer.querySelector('.drawer-list');
    list.innerHTML = '';
    (spot.notes || config.notes || []).forEach((text) => list.appendChild(el('p', { text })));

    drawer.classList.add('is-open');
    renderDrawerChart(spot.chart || config.chart || 'line', spot);
  }

  function closeDrawer() {
    const drawer = document.getElementById('detailDrawer');
    if (drawer) drawer.classList.remove('is-open');
  }

  function axisBase(type = 'category') {
    return {
      type,
      axisLine: { lineStyle: { color: 'rgba(135,192,229,.32)' } },
      axisTick: { show: false },
      axisLabel: { color: '#9fc9e9', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(92,162,210,.16)' } }
    };
  }

  function tooltip(trigger = 'axis') {
    return {
      trigger,
      backgroundColor: 'rgba(4, 18, 42, .94)',
      borderColor: 'rgba(54,224,255,.55)',
      textStyle: { color: '#e8f8ff' },
      axisPointer: {
        type: 'cross',
        lineStyle: { color: 'rgba(135,246,255,.9)', width: 1.2 },
        crossStyle: { color: 'rgba(135,246,255,.9)', width: 1.2 }
      }
    };
  }

  function lineOption(spot) {
    const labels = spot.labels || ['1月', '2月', '3月', '4月', '5月', '6月', '7月'];
    return {
      backgroundColor: 'transparent',
      color: palette,
      tooltip: tooltip(),
      legend: { top: 4, right: 8, textStyle: { color: '#bfefff', fontSize: 11 } },
      grid: { left: 38, right: 18, top: 38, bottom: 30 },
      xAxis: { ...axisBase(), boundaryGap: false, data: labels },
      yAxis: { ...axisBase('value'), axisLabel: { color: '#9fc9e9', fontSize: 10 } },
      series: (spot.series || [
        { name: '指数', data: [92, 98, 96, 106, 112, 108, 118] },
        { name: '均值', data: [88, 91, 94, 99, 103, 105, 109] }
      ]).map((item, idx) => ({
        name: item.name,
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        data: item.data,
        areaStyle: idx === 0 ? { color: 'rgba(54,224,255,.12)' } : undefined,
        lineStyle: { width: idx === 0 ? 3 : 2, shadowBlur: 8, shadowColor: palette[idx % palette.length] }
      }))
    };
  }

  function barOption(spot) {
    const labels = spot.labels || ['华东', '华中', '华南', '华北', '西南', '东北'];
    return {
      backgroundColor: 'transparent',
      tooltip: tooltip(),
      grid: { left: 36, right: 12, top: 24, bottom: 34 },
      xAxis: { ...axisBase(), data: labels },
      yAxis: axisBase('value'),
      series: [{
        name: spot.title || '排名',
        type: 'bar',
        barWidth: 16,
        data: spot.values || [128, 156, 184, 132, 98, 112],
        itemStyle: {
          borderRadius: [4, 4, 0, 0],
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#6ad8ff' },
            { offset: 1, color: '#1e79df' }
          ])
        }
      }]
    };
  }

  function pieOption(spot) {
    const data = spot.pie || [
      { name: '普通蛋', value: 42 },
      { name: '品牌蛋', value: 31 },
      { name: '功能蛋', value: 18 },
      { name: '其他', value: 9 }
    ];
    return {
      backgroundColor: 'transparent',
      color: palette,
      tooltip: tooltip('item'),
      legend: { bottom: 4, textStyle: { color: '#bfefff', fontSize: 11 } },
      series: [{
        name: spot.title,
        type: 'pie',
        radius: ['44%', '68%'],
        center: ['50%', '43%'],
        data,
        label: { color: '#e8f8ff', formatter: '{b}\n{d}%' },
        itemStyle: { borderColor: '#03152f', borderWidth: 2 }
      }]
    };
  }

  function radarOption(spot) {
    return {
      backgroundColor: 'transparent',
      color: palette,
      tooltip: tooltip('item'),
      radar: {
        radius: '62%',
        axisName: { color: '#cceeff', fontSize: 11 },
        splitLine: { lineStyle: { color: 'rgba(88,180,255,.26)' } },
        splitArea: { areaStyle: { color: ['rgba(54,224,255,.04)', 'rgba(54,224,255,.08)'] } },
        axisLine: { lineStyle: { color: 'rgba(88,180,255,.22)' } },
        indicator: spot.indicator || [
          { name: '价格', max: 100 },
          { name: '供给', max: 100 },
          { name: '物流', max: 100 },
          { name: '品牌', max: 100 },
          { name: '安全', max: 100 }
        ]
      },
      series: [{
        type: 'radar',
        data: [{ name: spot.title, value: spot.values || [82, 76, 91, 68, 88] }],
        areaStyle: { color: 'rgba(54,224,255,.2)' },
        lineStyle: { width: 2.5 },
        symbolSize: 5
      }]
    };
  }

  function gaugeOption(spot) {
    const value = spot.gaugeValue || 72.6;
    return {
      backgroundColor: 'transparent',
      series: [{
        type: 'gauge',
        min: 0,
        max: 100,
        radius: '88%',
        center: ['50%', '56%'],
        progress: { show: true, width: 16, itemStyle: { color: '#36e0ff' } },
        axisLine: {
          lineStyle: {
            width: 16,
            color: [[.35, '#5ce68b'], [.7, '#ffd24a'], [1, '#ff5a4d']]
          }
        },
        pointer: { width: 5, length: '62%' },
        axisLabel: { color: '#cceeff', distance: 20, fontSize: 10 },
        splitLine: { length: 13, lineStyle: { color: '#dff8ff' } },
        detail: { valueAnimation: true, color: '#36e0ff', fontSize: 38, fontWeight: 900, formatter: '{value}' },
        data: [{ value, name: spot.title }]
      }]
    };
  }

  function heatmapOption(spot) {
    const x = spot.xLabels || ['A', 'B', 'C', 'D', 'E', 'F'];
    const y = spot.yLabels || ['Ⅰ', 'Ⅱ', 'Ⅲ', 'Ⅳ', 'Ⅴ'];
    const data = [];
    for (let i = 0; i < x.length; i += 1) {
      for (let j = 0; j < y.length; j += 1) data.push([i, j, 42 + ((i * 17 + j * 23) % 54)]);
    }
    return {
      backgroundColor: 'transparent',
      tooltip: tooltip('item'),
      grid: { left: 42, right: 18, top: 18, bottom: 34 },
      xAxis: { ...axisBase(), data: x },
      yAxis: { ...axisBase(), data: y },
      visualMap: { show: false, min: 0, max: 100, inRange: { color: ['#0b3d78', '#36e0ff', '#ffd24a', '#ff5a4d'] } },
      series: [{ type: 'heatmap', data, label: { show: false }, itemStyle: { borderColor: 'rgba(2,18,38,.9)', borderWidth: 1 } }]
    };
  }

  function sankeyOption(spot) {
    return {
      backgroundColor: 'transparent',
      tooltip: tooltip('item'),
      series: [{
        type: 'sankey',
        top: 18,
        bottom: 18,
        left: 10,
        right: 22,
        nodeWidth: 12,
        nodeGap: 12,
        draggable: false,
        lineStyle: { color: 'gradient', opacity: .45 },
        label: { color: '#dff8ff', fontSize: 11 },
        data: spot.nodes || [
          { name: '产区' }, { name: '交易中心' }, { name: '渠道' }, { name: '消费者' }, { name: '数据产品' }
        ],
        links: spot.links || [
          { source: '产区', target: '交易中心', value: 38 },
          { source: '交易中心', target: '渠道', value: 26 },
          { source: '渠道', target: '消费者', value: 21 },
          { source: '交易中心', target: '数据产品', value: 16 }
        ]
      }]
    };
  }

  function funnelOption(spot) {
    return {
      backgroundColor: 'transparent',
      color: palette,
      tooltip: tooltip('item'),
      series: [{
        type: 'funnel',
        left: '8%',
        top: 22,
        bottom: 18,
        width: '84%',
        sort: 'descending',
        label: { color: '#e8f8ff', formatter: '{b}  {c}' },
        data: spot.funnel || [
          { name: '访问', value: 100 },
          { name: '调用', value: 78 },
          { name: '授权', value: 52 },
          { name: '成交', value: 31 }
        ]
      }]
    };
  }

  function renderDrawerChart(type, spot) {
    const chartEl = document.getElementById('drawerChart');
    if (!chartEl || !window.echarts) return;
    if (drawerChart) drawerChart.dispose();
    drawerChart = echarts.init(chartEl, null, { renderer: 'canvas' });
    const optionMap = {
      line: lineOption,
      bar: barOption,
      pie: pieOption,
      radar: radarOption,
      gauge: gaugeOption,
      heatmap: heatmapOption,
      sankey: sankeyOption,
      funnel: funnelOption
    };
    const optionFactory = optionMap[type] || lineOption;
    drawerChart.setOption(optionFactory(spot));
    setTimeout(() => drawerChart && drawerChart.resize(), 260);
  }

  function keyboardNav(config) {
    window.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') closeDrawer();
      const current = screens.findIndex((screen) => screen.id === config.id);
      if (event.key === 'ArrowLeft' && current > 0) location.href = screens[current - 1].href;
      if (event.key === 'ArrowRight' && current < screens.length - 1) location.href = screens[current + 1].href;
    });
  }

  function init() {
    const config = window.SCREEN_CONFIG || {};
    fitStage();
    buildSwitcher(config);
    buildHotspots(config);
    renderFlows(config);
    keyboardNav(config);
    document.getElementById('drawerClose')?.addEventListener('click', closeDrawer);
    window.addEventListener('resize', () => {
      fitStage();
      if (drawerChart) drawerChart.resize();
    });
    setTimeout(() => showToast('点击高亮区域查看交互数据'), 600);
  }

  document.addEventListener('DOMContentLoaded', init);
})();
