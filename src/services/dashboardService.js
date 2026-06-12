const { query } = require('../db');
const { fallbackOverview } = require('../data/fallback');

function formatDateTime(value) {
  if (!value) return null;
  if (value instanceof Date) return value.toISOString();
  return String(value).replace(' ', 'T');
}

function formatTickerTime(value) {
  if (!value) return '';
  const date = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(date.getTime())) return String(value).slice(11, 16);
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', hour12: false });
}

function formatWarningTime(value) {
  if (!value) return '';
  const date = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(date.getTime())) return String(value).slice(5, 16);
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const time = date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', hour12: false });
  return `${month}-${day} ${time}`;
}

function groupChartPoints(rows) {
  const charts = {
    apiUsage: [],
    priceTrend: [],
    forecast: []
  };

  const priceByLabel = new Map();
  rows.forEach((row) => {
    if (row.chart_code === 'api_usage') {
      charts.apiUsage.push({ label: row.axis_label, value: Number(row.point_value) });
      return;
    }

    if (row.chart_code === 'price_forecast') {
      charts.forecast.push({
        label: row.axis_label,
        value: Number(row.point_value),
        upper: row.upper_value == null ? null : Number(row.upper_value),
        lower: row.lower_value == null ? null : Number(row.lower_value)
      });
      return;
    }

    if (row.chart_code === 'price_trend') {
      const point = priceByLabel.get(row.axis_label) || { label: row.axis_label };
      if (row.series_code === 'national') point.national = Number(row.point_value);
      if (row.series_code === 'production') point.production = Number(row.point_value);
      if (row.series_code === 'sales') point.sales = Number(row.point_value);
      point.sortOrder = row.sort_order;
      priceByLabel.set(row.axis_label, point);
    }
  });

  charts.priceTrend = [...priceByLabel.values()].sort((a, b) => a.sortOrder - b.sortOrder)
    .map(({ sortOrder, ...point }) => point);

  return charts;
}

async function getOverviewFromDatabase() {
  const [refresh] = await query(
    `SELECT screen_code, screen_name, refreshed_at, source_note, quality_score
       FROM ads_screen_refresh
      WHERE screen_code = ? AND deleted_at IS NULL`,
    ['overview']
  );

  if (!refresh) {
    throw new Error('No overview refresh row found. Run npm run db:setup first.');
  }

  const [metrics, chartPoints, tradeTicker, warnings] = await Promise.all([
    query(
      `SELECT metric_code, metric_name, metric_value, unit, change_text, confidence_score
         FROM ads_dashboard_metric
        WHERE screen_code = ? AND deleted_at IS NULL
        ORDER BY sort_order ASC`,
      ['overview']
    ),
    query(
      `SELECT chart_code, series_code, series_name, axis_label, point_value, upper_value, lower_value, sort_order
         FROM ads_chart_point
        WHERE screen_code = ? AND deleted_at IS NULL
        ORDER BY chart_code ASC, sort_order ASC`,
      ['overview']
    ),
    query(
      `SELECT trade_time, origin_region, product_name, spec_name, price_yuan_per_jin, center_name, hot_flag
         FROM ads_trade_ticker
        WHERE screen_code = ? AND deleted_at IS NULL
        ORDER BY trade_time DESC
        LIMIT 8`,
      ['overview']
    ),
    query(
      `SELECT warning_time, warning_level, title, description
         FROM ads_warning_event
        WHERE screen_code = ? AND deleted_at IS NULL AND status = 'open'
        ORDER BY warning_time DESC
        LIMIT 5`,
      ['overview']
    )
  ]);

  return {
    meta: {
      screenCode: refresh.screen_code,
      screenName: refresh.screen_name,
      refreshedAt: formatDateTime(refresh.refreshed_at),
      sourceNote: refresh.source_note,
      qualityScore: Number(refresh.quality_score),
      dataSource: 'mysql'
    },
    metrics: metrics.map((metric) => ({
      code: metric.metric_code,
      name: metric.metric_name,
      value: Number(metric.metric_value),
      unit: metric.unit || '',
      changeText: metric.change_text || '',
      confidenceScore: Number(metric.confidence_score)
    })),
    charts: groupChartPoints(chartPoints),
    tradeTicker: tradeTicker.map((row) => ({
      time: formatTickerTime(row.trade_time),
      origin: row.origin_region,
      product: row.product_name,
      spec: row.spec_name,
      price: Number(row.price_yuan_per_jin),
      center: row.center_name,
      hot: Boolean(row.hot_flag)
    })),
    warnings: warnings.map((row) => ({
      level: row.warning_level,
      title: row.title,
      description: row.description,
      time: formatWarningTime(row.warning_time)
    }))
  };
}

async function getOverview() {
  try {
    return await getOverviewFromDatabase();
  } catch (error) {
    return {
      ...fallbackOverview,
      meta: {
        ...fallbackOverview.meta,
        dataSource: 'fallback',
        databaseError: error.message
      }
    };
  }
}

module.exports = { getOverview };
