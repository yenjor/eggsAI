USE egg_trade_demo;

INSERT INTO dim_region (region_code, region_name, parent_region_code, region_level, latitude, longitude, source_system)
VALUES
  ('CN', '全国', NULL, 'country', 35.861660, 104.195397, 'seed'),
  ('CN-HA', '河南省', 'CN', 'province', 34.765710, 113.753220, 'seed'),
  ('CN-SD', '山东省', 'CN', 'province', 36.668260, 117.020760, 'seed'),
  ('CN-HE', '河北省', 'CN', 'province', 38.042800, 114.514900, 'seed'),
  ('CN-LN', '辽宁省', 'CN', 'province', 41.835710, 123.429250, 'seed'),
  ('CN-JS', '江苏省', 'CN', 'province', 32.060710, 118.762950, 'seed'),
  ('CN-GD', '广东省', 'CN', 'province', 23.131710, 113.266270, 'seed'),
  ('CN-SC', '四川省', 'CN', 'province', 30.650890, 104.075720, 'seed')
ON DUPLICATE KEY UPDATE
  region_name = VALUES(region_name),
  updated_at = CURRENT_TIMESTAMP,
  deleted_at = NULL;

INSERT INTO dim_product (product_code, product_name, species, shell_color, egg_type, grade, size_code, brand_name, source_system)
VALUES
  ('EGG-BROWN-L', '褐壳蛋 L', '鸡蛋', '褐壳', '普通蛋', '一级', 'L', NULL, 'seed'),
  ('EGG-PINK-M', '粉壳蛋 M', '鸡蛋', '粉壳', '普通蛋', '一级', 'M', NULL, 'seed'),
  ('EGG-FUNC-SE', '富硒蛋', '鸡蛋', NULL, '功能蛋', '精品', 'M', '北峰优选', 'seed'),
  ('EGG-BRAND-FRESH', '品牌鲜鸡蛋', '鸡蛋', NULL, '品牌蛋', '精品', 'L', '北峰蛋业', 'seed')
ON DUPLICATE KEY UPDATE
  product_name = VALUES(product_name),
  updated_at = CURRENT_TIMESTAMP,
  deleted_at = NULL;

INSERT INTO dim_trade_center (center_code, center_name, region_code, capacity_ton, latitude, longitude, source_system)
VALUES
  ('CENTER-BJ', '北京交易中心', 'CN-HE', 8200.00, 39.904200, 116.407400, 'seed'),
  ('CENTER-SH', '上海交易中心', 'CN-JS', 9500.00, 31.230400, 121.473700, 'seed'),
  ('CENTER-ZZ', '郑州交易中心', 'CN-HA', 8800.00, 34.746600, 113.625400, 'seed'),
  ('CENTER-GZ', '广州交易中心', 'CN-GD', 7800.00, 23.129100, 113.264400, 'seed'),
  ('CENTER-CD', '成都交易中心', 'CN-SC', 6200.00, 30.572300, 104.066500, 'seed')
ON DUPLICATE KEY UPDATE
  center_name = VALUES(center_name),
  updated_at = CURRENT_TIMESTAMP,
  deleted_at = NULL;

INSERT INTO ads_screen_refresh (screen_code, screen_name, refreshed_at, source_note, quality_score, source_system)
VALUES (
  'overview',
  '全国蛋品产业指数驾驶舱',
  '2025-05-23 10:30:00',
  '农业农村部监测数据、全国交易中心成交数据、企业库存物流与质检数据',
  96.80,
  'gold_model'
)
ON DUPLICATE KEY UPDATE
  refreshed_at = VALUES(refreshed_at),
  source_note = VALUES(source_note),
  quality_score = VALUES(quality_score),
  updated_at = CURRENT_TIMESTAMP,
  deleted_at = NULL;

DELETE FROM ads_dashboard_metric WHERE screen_code = 'overview';
INSERT INTO ads_dashboard_metric
  (screen_code, metric_code, metric_name, metric_value, unit, change_text, sort_order, observed_at, confidence_score, source_system)
VALUES
  ('overview', 'trade_amount', '今日交易额', 1287654.00, '万元', '较昨日 +8.62% ↑', 1, '2025-05-23 10:30:00', 98.20, 'trade_center'),
  ('overview', 'trade_volume', '今日交易量', 4856.00, '吨', '较昨日 +6.98% ↑', 2, '2025-05-23 10:30:00', 98.00, 'trade_center'),
  ('overview', 'national_price', '全国均价', 5.48, '元/斤', '较昨日 +0.06元 ↑', 3, '2025-05-23 10:30:00', 96.50, 'price_monitor'),
  ('overview', 'prosperity_index', '综合景气指数', 112.70, NULL, '较昨日 +2.31 ↑', 4, '2025-05-23 10:30:00', 94.10, 'index_model'),
  ('overview', 'inventory_days', '库存保障天数', 23.00, '天', '较昨日 +1 ↑', 5, '2025-05-23 10:30:00', 95.20, 'wms'),
  ('overview', 'warning_count', '预警事件', 12.00, '起', '较昨日 +3 起', 6, '2025-05-23 10:30:00', 97.30, 'warning_model');

DELETE FROM ads_chart_point WHERE screen_code = 'overview';
INSERT INTO ads_chart_point
  (screen_code, chart_code, series_code, series_name, axis_label, point_value, sort_order, observed_at, source_system)
VALUES
  ('overview', 'api_usage', 'api_calls', '调用量', '5-17', 820, 1, '2025-05-23 10:30:00', 'api_gateway'),
  ('overview', 'api_usage', 'api_calls', '调用量', '5-18', 910, 2, '2025-05-23 10:30:00', 'api_gateway'),
  ('overview', 'api_usage', 'api_calls', '调用量', '5-19', 1030, 3, '2025-05-23 10:30:00', 'api_gateway'),
  ('overview', 'api_usage', 'api_calls', '调用量', '5-20', 1120, 4, '2025-05-23 10:30:00', 'api_gateway'),
  ('overview', 'api_usage', 'api_calls', '调用量', '5-21', 1240, 5, '2025-05-23 10:30:00', 'api_gateway'),
  ('overview', 'api_usage', 'api_calls', '调用量', '5-22', 1360, 6, '2025-05-23 10:30:00', 'api_gateway'),
  ('overview', 'api_usage', 'api_calls', '调用量', '5-23', 1480, 7, '2025-05-23 10:30:00', 'api_gateway');

INSERT INTO ads_chart_point
  (screen_code, chart_code, series_code, series_name, axis_label, point_value, sort_order, observed_at, source_system)
VALUES
  ('overview', 'price_trend', 'national', '全国均价', '4-23', 4.50, 1, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '4-25', 4.70, 2, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '4-27', 4.60, 3, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '4-29', 4.90, 4, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-1', 4.70, 5, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-3', 5.00, 6, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-5', 4.60, 7, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-7', 4.50, 8, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-9', 4.80, 9, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-11', 4.90, 10, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-13', 5.10, 11, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-15', 5.00, 12, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-17', 5.20, 13, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-19', 5.10, 14, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'national', '全国均价', '5-21', 5.30, 15, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '4-23', 5.30, 1, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '4-25', 5.80, 2, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '4-27', 6.10, 3, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '4-29', 5.70, 4, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-1', 6.00, 5, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-3', 5.90, 6, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-5', 5.60, 7, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-7', 5.50, 8, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-9', 5.80, 9, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-11', 5.70, 10, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-13', 6.00, 11, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-15', 5.90, 12, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-17', 6.10, 13, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-19', 5.80, 14, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'production', '主产区均价', '5-21', 6.20, 15, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '4-23', 5.00, 1, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '4-25', 5.30, 2, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '4-27', 5.50, 3, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '4-29', 5.10, 4, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-1', 5.40, 5, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-3', 5.20, 6, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-5', 5.60, 7, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-7', 5.30, 8, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-9', 5.50, 9, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-11', 5.40, 10, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-13', 5.70, 11, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-15', 5.60, 12, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-17', 5.80, 13, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-19', 5.70, 14, '2025-05-23 10:30:00', 'price_monitor'),
  ('overview', 'price_trend', 'sales', '主销区均价', '5-21', 5.90, 15, '2025-05-23 10:30:00', 'price_monitor');

INSERT INTO ads_chart_point
  (screen_code, chart_code, series_code, series_name, axis_label, point_value, upper_value, lower_value, sort_order, observed_at, source_system)
VALUES
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-23', 5.48, 6.05, 4.85, 1, '2025-05-23 10:30:00', 'forecast_model'),
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-24', 5.68, 6.20, 5.02, 2, '2025-05-23 10:30:00', 'forecast_model'),
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-25', 5.82, 6.36, 5.10, 3, '2025-05-23 10:30:00', 'forecast_model'),
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-26', 5.92, 6.50, 5.18, 4, '2025-05-23 10:30:00', 'forecast_model'),
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-27', 5.78, 6.42, 5.04, 5, '2025-05-23 10:30:00', 'forecast_model'),
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-28', 5.96, 6.32, 5.12, 6, '2025-05-23 10:30:00', 'forecast_model'),
  ('overview', 'price_forecast', 'forecast', '预测均价', '5-29', 5.88, 6.55, 5.02, 7, '2025-05-23 10:30:00', 'forecast_model');

DELETE FROM ads_trade_ticker WHERE screen_code = 'overview';
INSERT INTO ads_trade_ticker
  (screen_code, trade_time, origin_region, product_name, spec_name, price_yuan_per_jin, center_name, hot_flag, source_system)
VALUES
  ('overview', '2025-05-23 10:30:00', '辽宁 朝阳', '褐壳蛋', 'L', 5.52, '北京', 1, 'trade_center'),
  ('overview', '2025-05-23 10:29:00', '河南 商丘', '粉壳蛋', 'M', 5.46, '郑州', 0, 'trade_center'),
  ('overview', '2025-05-23 10:28:00', '山东 德州', '褐壳蛋', 'L', 5.55, '济南', 0, 'trade_center'),
  ('overview', '2025-05-23 10:27:00', '河北 邯郸', '粉壳蛋', 'M', 5.40, '北京', 0, 'trade_center'),
  ('overview', '2025-05-23 10:26:00', '江苏 宿迁', '褐壳蛋', 'L', 5.60, '上海', 0, 'trade_center');

DELETE FROM ads_warning_event WHERE screen_code = 'overview';
INSERT INTO ads_warning_event
  (screen_code, warning_time, warning_type, warning_level, title, description, status, source_system)
VALUES
  ('overview', '2025-05-23 10:20:00', 'price_high', 'red', '高价预警', '北京地区鸡蛋均价连续3日上涨，当前均价6.15元/斤，较均值+12.6%', 'open', 'warning_model'),
  ('overview', '2025-05-23 09:45:00', 'supply_tight', 'orange', '供给偏紧', '河北、山西部分地区供应偏紧，库存保障天数低于10天', 'open', 'warning_model'),
  ('overview', '2025-05-23 09:30:00', 'transport_delay', 'yellow', '运输延误', '受降雨影响，河南至华南线路运输时效延长，预计延误6-12小时', 'open', 'warning_model');
