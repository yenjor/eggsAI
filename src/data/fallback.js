const fallbackOverview = {
  meta: {
    screenCode: 'overview',
    screenName: '全国蛋品产业指数驾驶舱',
    refreshedAt: '2025-05-23T10:30:00+08:00',
    sourceNote: '演示 fallback 数据：农业农村部监测、交易中心成交、企业库存物流与质检数据',
    qualityScore: 92.5,
    dataSource: 'fallback'
  },
  metrics: [
    { code: 'trade_amount', name: '今日交易额', value: 1287654, unit: '万元', changeText: '较昨日 +8.62% ↑' },
    { code: 'trade_volume', name: '今日交易量', value: 4856, unit: '吨', changeText: '较昨日 +6.98% ↑' },
    { code: 'national_price', name: '全国均价', value: 5.48, unit: '元/斤', changeText: '较昨日 +0.06元 ↑' },
    { code: 'prosperity_index', name: '综合景气指数', value: 112.7, unit: '', changeText: '较昨日 +2.31 ↑' },
    { code: 'inventory_days', name: '库存保障天数', value: 23, unit: '天', changeText: '较昨日 +1 ↑' },
    { code: 'warning_count', name: '预警事件', value: 12, unit: '起', changeText: '较昨日 +3 起' }
  ],
  charts: {
    apiUsage: [
      { label: '5-17', value: 820 },
      { label: '5-18', value: 910 },
      { label: '5-19', value: 1030 },
      { label: '5-20', value: 1120 },
      { label: '5-21', value: 1240 },
      { label: '5-22', value: 1360 },
      { label: '5-23', value: 1480 }
    ],
    priceTrend: [
      { label: '4-23', national: 4.5, production: 5.3, sales: 5.0 },
      { label: '4-25', national: 4.7, production: 5.8, sales: 5.3 },
      { label: '4-27', national: 4.6, production: 6.1, sales: 5.5 },
      { label: '4-29', national: 4.9, production: 5.7, sales: 5.1 },
      { label: '5-1', national: 4.7, production: 6.0, sales: 5.4 },
      { label: '5-3', national: 5.0, production: 5.9, sales: 5.2 },
      { label: '5-5', national: 4.6, production: 5.6, sales: 5.6 },
      { label: '5-7', national: 4.5, production: 5.5, sales: 5.3 },
      { label: '5-9', national: 4.8, production: 5.8, sales: 5.5 },
      { label: '5-11', national: 4.9, production: 5.7, sales: 5.4 },
      { label: '5-13', national: 5.1, production: 6.0, sales: 5.7 },
      { label: '5-15', national: 5.0, production: 5.9, sales: 5.6 },
      { label: '5-17', national: 5.2, production: 6.1, sales: 5.8 },
      { label: '5-19', national: 5.1, production: 5.8, sales: 5.7 },
      { label: '5-21', national: 5.3, production: 6.2, sales: 5.9 }
    ],
    forecast: [
      { label: '5-23', value: 5.48, upper: 6.05, lower: 4.85 },
      { label: '5-24', value: 5.68, upper: 6.20, lower: 5.02 },
      { label: '5-25', value: 5.82, upper: 6.36, lower: 5.10 },
      { label: '5-26', value: 5.92, upper: 6.50, lower: 5.18 },
      { label: '5-27', value: 5.78, upper: 6.42, lower: 5.04 },
      { label: '5-28', value: 5.96, upper: 6.32, lower: 5.12 },
      { label: '5-29', value: 5.88, upper: 6.55, lower: 5.02 }
    ]
  },
  tradeTicker: [
    { time: '10:30', origin: '辽宁 朝阳', product: '褐壳蛋', spec: 'L', price: 5.52, center: '北京', hot: true },
    { time: '10:29', origin: '河南 商丘', product: '粉壳蛋', spec: 'M', price: 5.46, center: '郑州', hot: false },
    { time: '10:28', origin: '山东 德州', product: '褐壳蛋', spec: 'L', price: 5.55, center: '济南', hot: false },
    { time: '10:27', origin: '河北 邯郸', product: '粉壳蛋', spec: 'M', price: 5.40, center: '北京', hot: false },
    { time: '10:26', origin: '江苏 宿迁', product: '褐壳蛋', spec: 'L', price: 5.60, center: '上海', hot: false }
  ],
  warnings: [
    { level: 'red', title: '高价预警', description: '北京地区鸡蛋均价连续3日上涨，当前均价6.15元/斤，较均值+12.6%', time: '05-23 10:20' },
    { level: 'orange', title: '供给偏紧', description: '河北、山西部分地区供应偏紧，库存保障天数低于10天', time: '05-23 09:45' },
    { level: 'yellow', title: '运输延误', description: '受降雨影响，河南至华南线路运输时效延长，预计延误6-12小时', time: '05-23 09:30' }
  ]
};

module.exports = { fallbackOverview };
