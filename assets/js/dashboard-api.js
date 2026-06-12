(function () {
  const API_BASE = window.DASHBOARD_API_BASE || (window.location.protocol === 'file:' ? 'http://localhost:3000' : '');
  const metricNameToCode = {
    '今日交易额': 'trade_amount',
    '今日交易量': 'trade_volume',
    '全国均价': 'national_price',
    '综合景气指数': 'prosperity_index',
    '库存保障天数': 'inventory_days',
    '预警事件': 'warning_count'
  };

  function getChart(id) {
    const el = document.getElementById(id);
    if (!el || !window.echarts) return null;
    return window.echarts.getInstanceByDom(el);
  }

  function formatValue(value) {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return value;
    if (Math.abs(numeric) >= 10000) return Math.round(numeric).toLocaleString('en-US');
    if (Number.isInteger(numeric)) return String(numeric);
    return numeric.toFixed(numeric < 10 ? 2 : 2).replace(/\.00$/, '');
  }

  async function fetchJson(path) {
    const response = await fetch(`${API_BASE}${path}`, { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
    return response.json();
  }

  function updateMetrics(metrics) {
    const byCode = Object.fromEntries(metrics.map((metric) => [metric.code, metric]));
    document.querySelectorAll('.metric-strip .metric-card').forEach((card) => {
      const name = card.querySelector('.metric-name')?.textContent.trim();
      const metric = byCode[metricNameToCode[name]];
      if (!metric) return;
      const valueEl = card.querySelector('.metric-value');
      const changeEl = card.querySelector('.change');
      if (valueEl) {
        valueEl.dataset.count = String(metric.value);
        valueEl.innerHTML = `${formatValue(metric.value)}${metric.unit ? `<small>${metric.unit}</small>` : ''}`;
      }
      if (changeEl && metric.changeText) changeEl.textContent = metric.changeText;
    });
  }

  function updateApiUsage(points) {
    const chart = getChart('apiUsageChart');
    if (!chart || !points?.length) return;
    chart.setOption({
      xAxis: { data: points.map((point) => point.label) },
      series: [{ name: '调用量', data: points.map((point) => Number(point.value)) }]
    });
  }

  function updatePriceTrend(points) {
    const chart = getChart('eggPriceChart');
    if (!chart || !points?.length) return;
    chart.setOption({
      xAxis: { data: points.map((point) => point.label) },
      series: [
        { name: '全国均价', data: points.map((point) => Number(point.national)) },
        { name: '主产区均价', data: points.map((point) => Number(point.production)) },
        { name: '主销区均价', data: points.map((point) => Number(point.sales)) }
      ]
    });
  }

  function updateProsperity(metrics) {
    const chart = getChart('prosperityGaugeChart');
    const metric = metrics.find((item) => item.code === 'prosperity_index');
    if (!chart || !metric) return;
    chart.setOption({ series: [{ data: [{ value: Number(metric.value), name: '' }] }] });
    const caption = document.querySelector('.prosperity-caption .change');
    if (caption && metric.changeText) caption.textContent = metric.changeText;
  }

  function updateForecast(points) {
    const chart = getChart('forecastChart');
    if (!chart || !points?.length) return;
    chart.setOption({
      xAxis: { data: points.map((point) => point.label) },
      series: [
        { name: '预测均价', data: points.map((point) => Number(point.value)) },
        { name: '置信上限', data: points.map((point) => Number(point.upper)) },
        { name: '置信下限', data: points.map((point) => Number(point.lower)) }
      ]
    });
  }

  function updateTicker(rows) {
    const tbody = document.getElementById('tradeTicker');
    if (!tbody || !rows?.length) return;
    window.__dashboardApiTicker = true;
    tbody.innerHTML = rows.slice(0, 5).map((row) => (
      `<tr class="${row.hot ? 'hot' : ''}"><td>${row.time}</td><td>${row.origin}</td><td>${row.product}</td><td>${row.spec}</td><td>${Number(row.price).toFixed(2)}</td><td>${row.center}</td></tr>`
    )).join('');
  }

  function warningIcon(level) {
    if (level === 'red') return 'icon-warning-high-price.png';
    if (level === 'yellow') return 'icon-warning-transport-delay.png';
    return 'icon-warning-supply-risk.png';
  }

  function updateWarnings(warnings) {
    const list = document.querySelector('.warning-list');
    if (!list || !warnings?.length) return;
    list.innerHTML = warnings.slice(0, 3).map((warning) => (
      `<div class="warning ${warning.level === 'red' ? 'red' : warning.level === 'yellow' ? 'yellow' : ''}"><img src="assets/icons/${warningIcon(warning.level)}" alt="" /><strong>${warning.title}</strong><p>${warning.description}</p><time>${warning.time}</time></div>`
    )).join('');
  }

  function updateFooter(meta) {
    const footer = document.querySelector('.footer-note');
    if (!footer || !meta?.sourceNote) return;
    footer.textContent = `注：数据来源于${meta.sourceNote}。当前数据层：${meta.dataSource === 'mysql' ? 'MySQL' : 'Fallback'}`;
  }

  function updateInsight(insights) {
    const summary = document.getElementById('aiInsightSummary');
    if (!summary || !insights) return;
    const action = Array.isArray(insights.actions) && insights.actions.length ? insights.actions[0] : '';
    summary.textContent = action || insights.summary || 'AI经营建议暂无更新';
    summary.title = [
      insights.summary,
      ...(insights.actions || []),
      ...(insights.risks || [])
    ].filter(Boolean).join('\n');
  }

  async function loadOverview() {
    try {
      const data = await fetchJson('/api/dashboard/overview');
      updateMetrics(data.metrics || []);
      updateApiUsage(data.charts?.apiUsage || []);
      updatePriceTrend(data.charts?.priceTrend || []);
      updateProsperity(data.metrics || []);
      updateForecast(data.charts?.forecast || []);
      updateTicker(data.tradeTicker || []);
      updateWarnings(data.warnings || []);
      updateFooter(data.meta);
      window.dispatchEvent(new Event('resize'));
    } catch (error) {
      updateInsight({ summary: '后端服务未连接，当前显示静态演示数据。', actions: ['启动 Node 服务后将自动接入 MySQL 与 AI 洞察。'] });
      console.warn('Dashboard API unavailable:', error);
    }
  }

  async function loadInsights() {
    try {
      const data = await fetchJson('/api/ai/insights?screen=overview');
      updateInsight(data.insights);
    } catch (error) {
      updateInsight({ summary: 'AI洞察服务未连接。', actions: ['确认服务已启动，或配置 OPENAI_API_KEY 启用模型分析。'] });
      console.warn('AI insights unavailable:', error);
    }
  }

  window.addEventListener('load', () => {
    loadOverview();
    loadInsights();
    setInterval(loadOverview, 60 * 1000);
    setInterval(loadInsights, 5 * 60 * 1000);
  });
})();
