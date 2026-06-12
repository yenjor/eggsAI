CREATE DATABASE IF NOT EXISTS egg_trade_demo
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE egg_trade_demo;

CREATE TABLE IF NOT EXISTS dim_region (
  region_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  region_code VARCHAR(32) NOT NULL,
  region_name VARCHAR(80) NOT NULL,
  parent_region_code VARCHAR(32) NULL,
  region_level ENUM('country', 'province', 'city', 'county', 'market_area') NOT NULL,
  latitude DECIMAL(10, 6) NULL,
  longitude DECIMAL(10, 6) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'seed',
  PRIMARY KEY (region_id),
  UNIQUE KEY uk_dim_region_code (region_code),
  KEY idx_dim_region_parent (parent_region_code),
  KEY idx_dim_region_level (region_level)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_product (
  product_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  product_code VARCHAR(32) NOT NULL,
  product_name VARCHAR(120) NOT NULL,
  species VARCHAR(40) NOT NULL DEFAULT '鸡蛋',
  shell_color VARCHAR(40) NULL,
  egg_type VARCHAR(40) NULL,
  grade VARCHAR(20) NULL,
  size_code VARCHAR(20) NULL,
  brand_name VARCHAR(120) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'seed',
  PRIMARY KEY (product_id),
  UNIQUE KEY uk_dim_product_code (product_code),
  KEY idx_dim_product_type (egg_type),
  KEY idx_dim_product_brand (brand_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_trade_center (
  center_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  center_code VARCHAR(32) NOT NULL,
  center_name VARCHAR(120) NOT NULL,
  region_code VARCHAR(32) NOT NULL,
  capacity_ton DECIMAL(14, 2) NULL,
  latitude DECIMAL(10, 6) NULL,
  longitude DECIMAL(10, 6) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'seed',
  PRIMARY KEY (center_id),
  UNIQUE KEY uk_dim_trade_center_code (center_code),
  KEY idx_dim_trade_center_region (region_code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_trade_order (
  order_id VARCHAR(64) NOT NULL,
  center_code VARCHAR(32) NOT NULL,
  buyer_code VARCHAR(64) NULL,
  seller_code VARCHAR(64) NULL,
  product_code VARCHAR(32) NOT NULL,
  origin_region_code VARCHAR(32) NULL,
  trade_time DATETIME NOT NULL,
  qty_kg DECIMAL(18, 3) NOT NULL,
  price_yuan_per_kg DECIMAL(12, 4) NOT NULL,
  amount_yuan DECIMAL(18, 2) NOT NULL,
  order_status VARCHAR(32) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL,
  PRIMARY KEY (order_id),
  KEY idx_fact_trade_order_time (trade_time),
  KEY idx_fact_trade_order_center_time (center_code, trade_time),
  KEY idx_fact_trade_order_product_time (product_code, trade_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_price_quote (
  quote_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  quote_time DATETIME NOT NULL,
  region_code VARCHAR(32) NOT NULL,
  market_code VARCHAR(64) NULL,
  product_code VARCHAR(32) NOT NULL,
  price_type VARCHAR(32) NOT NULL,
  price_yuan_per_jin DECIMAL(12, 4) NOT NULL,
  confidence_score DECIMAL(5, 2) NOT NULL DEFAULT 100,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL,
  PRIMARY KEY (quote_id),
  KEY idx_fact_price_quote_time (quote_time),
  KEY idx_fact_price_quote_region_product (region_code, product_code, quote_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_inventory_snapshot (
  snapshot_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  snapshot_time DATETIME NOT NULL,
  warehouse_code VARCHAR(64) NOT NULL,
  center_code VARCHAR(32) NULL,
  product_code VARCHAR(32) NOT NULL,
  qty_kg DECIMAL(18, 3) NOT NULL,
  safety_qty_kg DECIMAL(18, 3) NULL,
  batch_count INT UNSIGNED NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL,
  PRIMARY KEY (snapshot_id),
  KEY idx_fact_inventory_time (snapshot_time),
  KEY idx_fact_inventory_center_product (center_code, product_code, snapshot_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_logistics_trip (
  trip_id VARCHAR(64) NOT NULL,
  vehicle_code VARCHAR(64) NOT NULL,
  route_code VARCHAR(64) NOT NULL,
  order_id VARCHAR(64) NULL,
  depart_time DATETIME NOT NULL,
  arrive_time DATETIME NULL,
  cargo_qty_kg DECIMAL(18, 3) NOT NULL,
  punctual_flag TINYINT(1) NULL,
  loss_rate DECIMAL(8, 4) NULL,
  trip_status VARCHAR(32) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL,
  PRIMARY KEY (trip_id),
  KEY idx_fact_logistics_depart (depart_time),
  KEY idx_fact_logistics_route (route_code, depart_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_quality_inspection (
  inspection_id VARCHAR(64) NOT NULL,
  batch_code VARCHAR(64) NOT NULL,
  product_code VARCHAR(32) NOT NULL,
  lab_code VARCHAR(64) NOT NULL,
  inspect_time DATETIME NOT NULL,
  item_code VARCHAR(64) NOT NULL,
  result_value DECIMAL(14, 4) NULL,
  limit_value DECIMAL(14, 4) NULL,
  result_text VARCHAR(120) NULL,
  pass_flag TINYINT(1) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL,
  PRIMARY KEY (inspection_id),
  KEY idx_fact_quality_batch (batch_code),
  KEY idx_fact_quality_time (inspect_time),
  KEY idx_fact_quality_product_item (product_code, item_code, inspect_time)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ads_screen_refresh (
  screen_code VARCHAR(64) NOT NULL,
  screen_name VARCHAR(120) NOT NULL,
  refreshed_at DATETIME NOT NULL,
  source_note VARCHAR(500) NOT NULL,
  quality_score DECIMAL(5, 2) NOT NULL DEFAULT 100,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'gold_model',
  PRIMARY KEY (screen_code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ads_dashboard_metric (
  metric_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  screen_code VARCHAR(64) NOT NULL,
  metric_code VARCHAR(64) NOT NULL,
  metric_name VARCHAR(120) NOT NULL,
  metric_value DECIMAL(18, 4) NOT NULL,
  unit VARCHAR(32) NULL,
  change_text VARCHAR(120) NULL,
  sort_order INT NOT NULL DEFAULT 0,
  observed_at DATETIME NOT NULL,
  confidence_score DECIMAL(5, 2) NOT NULL DEFAULT 100,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'gold_model',
  PRIMARY KEY (metric_id),
  UNIQUE KEY uk_ads_metric (screen_code, metric_code, observed_at),
  KEY idx_ads_metric_screen_order (screen_code, sort_order)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ads_chart_point (
  point_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  screen_code VARCHAR(64) NOT NULL,
  chart_code VARCHAR(64) NOT NULL,
  series_code VARCHAR(64) NOT NULL,
  series_name VARCHAR(120) NOT NULL,
  axis_label VARCHAR(40) NOT NULL,
  point_value DECIMAL(18, 4) NOT NULL,
  upper_value DECIMAL(18, 4) NULL,
  lower_value DECIMAL(18, 4) NULL,
  sort_order INT NOT NULL,
  observed_at DATETIME NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'gold_model',
  PRIMARY KEY (point_id),
  UNIQUE KEY uk_ads_chart_point (screen_code, chart_code, series_code, axis_label, observed_at),
  KEY idx_ads_chart_point_lookup (screen_code, chart_code, sort_order)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ads_trade_ticker (
  ticker_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  screen_code VARCHAR(64) NOT NULL,
  trade_time DATETIME NOT NULL,
  origin_region VARCHAR(120) NOT NULL,
  product_name VARCHAR(120) NOT NULL,
  spec_name VARCHAR(40) NOT NULL,
  price_yuan_per_jin DECIMAL(12, 4) NOT NULL,
  center_name VARCHAR(120) NOT NULL,
  hot_flag TINYINT(1) NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'trade_center',
  PRIMARY KEY (ticker_id),
  KEY idx_ads_trade_ticker_screen_time (screen_code, trade_time DESC)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ads_warning_event (
  warning_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  screen_code VARCHAR(64) NOT NULL,
  warning_time DATETIME NOT NULL,
  warning_type VARCHAR(80) NOT NULL,
  warning_level ENUM('yellow', 'orange', 'red') NOT NULL,
  title VARCHAR(120) NOT NULL,
  description VARCHAR(500) NOT NULL,
  status VARCHAR(40) NOT NULL DEFAULT 'open',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'warning_model',
  PRIMARY KEY (warning_id),
  KEY idx_ads_warning_screen_time (screen_code, warning_time DESC),
  KEY idx_ads_warning_level (warning_level, status)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_data_source (
  source_id VARCHAR(64) NOT NULL,
  source_name VARCHAR(160) NOT NULL,
  source_type ENUM('official', 'exchange', 'industry', 'enterprise', 'weather', 'policy', 'derived') NOT NULL,
  owner_org VARCHAR(160) NULL,
  source_url VARCHAR(600) NULL,
  access_method VARCHAR(80) NOT NULL DEFAULT 'web',
  refresh_frequency VARCHAR(40) NOT NULL DEFAULT 'manual',
  auth_required TINYINT(1) NOT NULL DEFAULT 0,
  reliability_level ENUM('A', 'B', 'C') NOT NULL DEFAULT 'B',
  coverage_note VARCHAR(500) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'source_catalog',
  PRIMARY KEY (source_id),
  KEY idx_dim_data_source_type (source_type, reliability_level)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_dashboard_metric_catalog (
  metric_catalog_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  screen_code VARCHAR(64) NOT NULL,
  screen_name VARCHAR(120) NOT NULL,
  metric_code VARCHAR(96) NOT NULL,
  metric_name VARCHAR(160) NOT NULL,
  metric_group VARCHAR(120) NULL,
  unit VARCHAR(40) NULL,
  time_grain ENUM('realtime', 'hour', 'day', 'week', 'month', 'quarter', 'year') NOT NULL DEFAULT 'day',
  entity_grain VARCHAR(120) NOT NULL DEFAULT 'national',
  data_category VARCHAR(80) NOT NULL,
  metric_definition VARCHAR(800) NULL,
  recommended_source_ids JSON NULL,
  transform_rule VARCHAR(800) NULL,
  recommended_table VARCHAR(80) NOT NULL DEFAULT 'fact_industry_metric_observation',
  ai_usage VARCHAR(300) NULL,
  collection_query VARCHAR(500) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'metric_catalog',
  PRIMARY KEY (metric_catalog_id),
  UNIQUE KEY uk_metric_catalog (screen_code, metric_code),
  KEY idx_metric_catalog_screen (screen_code, metric_group),
  KEY idx_metric_catalog_category (data_category)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_industry_metric_observation (
  observation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  metric_code VARCHAR(96) NOT NULL,
  observed_at DATETIME NOT NULL,
  period_start DATETIME NULL,
  period_end DATETIME NULL,
  region_code VARCHAR(32) NULL,
  product_code VARCHAR(32) NULL,
  entity_code VARCHAR(80) NULL,
  metric_value DECIMAL(20, 6) NULL,
  metric_text VARCHAR(300) NULL,
  unit VARCHAR(40) NULL,
  source_id VARCHAR(64) NOT NULL,
  source_url VARCHAR(600) NULL,
  confidence_score DECIMAL(5, 2) NOT NULL DEFAULT 80,
  raw_payload JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'industry_collection',
  PRIMARY KEY (observation_id),
  UNIQUE KEY uk_industry_observation (metric_code, observed_at, source_id, region_code, product_code, entity_code),
  KEY idx_industry_metric_time (metric_code, observed_at),
  KEY idx_industry_source_time (source_id, observed_at),
  KEY idx_industry_region_product (region_code, product_code, observed_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_collection_task (
  task_code VARCHAR(96) NOT NULL,
  metric_code VARCHAR(96) NOT NULL,
  task_name VARCHAR(180) NOT NULL,
  collection_method ENUM('firecrawl_search', 'firecrawl_scrape', 'manual_import', 'api', 'computed') NOT NULL,
  firecrawl_query VARCHAR(500) NULL,
  target_url VARCHAR(600) NULL,
  extraction_schema JSON NULL,
  schedule_text VARCHAR(80) NOT NULL DEFAULT 'manual',
  task_status ENUM('active', 'paused', 'blocked') NOT NULL DEFAULT 'active',
  last_run_at DATETIME NULL,
  last_status VARCHAR(80) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'collection_plan',
  PRIMARY KEY (task_code),
  KEY idx_collection_task_metric (metric_code),
  KEY idx_collection_task_status (task_status, collection_method)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ai_insight_cache (
  cache_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  screen_code VARCHAR(64) NOT NULL,
  context_hash CHAR(64) NOT NULL,
  provider VARCHAR(32) NOT NULL,
  model_name VARCHAR(80) NULL,
  insight_json JSON NOT NULL,
  generated_at DATETIME NOT NULL,
  expires_at DATETIME NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  deleted_at TIMESTAMP NULL,
  source_system VARCHAR(64) NOT NULL DEFAULT 'ai_service',
  PRIMARY KEY (cache_id),
  UNIQUE KEY uk_ai_insight_cache (screen_code, context_hash),
  KEY idx_ai_insight_cache_expire (expires_at)
) ENGINE=InnoDB;
