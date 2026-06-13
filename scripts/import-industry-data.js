const fs = require('fs');
const path = require('path');
const { getPool } = require('../src/db');

const datasetPath = path.join(__dirname, '..', 'data', 'industry', 'egg_dashboard_industry_data.json');

const categoryByScreen = {
  overview: 'dashboard_overview',
  region03: 'production_trade',
  category04: 'category_product',
  transport05: 'logistics',
  trade06: 'trading_center',
  bay07: 'regional_supply_demand',
  prosperity08: 'prosperity_warning',
  quality09: 'quality_brand',
  data10: 'data_factor'
};

const entityByScreen = {
  overview: 'national',
  region03: 'region',
  category04: 'product_category',
  transport05: 'route',
  trade06: 'trade_center',
  bay07: 'city',
  prosperity08: 'national',
  quality09: 'batch_brand',
  data10: 'data_product'
};

function jsonParam(value) {
  return value == null ? null : JSON.stringify(value);
}

function toDateTime(value) {
  if (!value) return null;
  return String(value).slice(0, 19).replace('T', ' ');
}

async function upsertSources(conn, sources) {
  const sql = `
    INSERT INTO dim_data_source (
      source_id, source_name, source_type, owner_org, source_url, access_method,
      refresh_frequency, auth_required, reliability_level, coverage_note
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON DUPLICATE KEY UPDATE
      source_name = VALUES(source_name),
      source_type = VALUES(source_type),
      owner_org = VALUES(owner_org),
      source_url = VALUES(source_url),
      access_method = VALUES(access_method),
      refresh_frequency = VALUES(refresh_frequency),
      auth_required = VALUES(auth_required),
      reliability_level = VALUES(reliability_level),
      coverage_note = VALUES(coverage_note),
      updated_at = CURRENT_TIMESTAMP
  `;

  for (const source of sources) {
    await conn.execute(sql, [
      source.source_id,
      source.name,
      source.type,
      source.owner_org || null,
      source.url || null,
      source.access_method || 'web',
      source.refresh_frequency || 'manual',
      source.auth_required ? 1 : 0,
      source.level || 'B',
      Array.isArray(source.metrics) ? source.metrics.join(',') : null
    ]);
  }
}

async function upsertMetricCatalog(conn, screens) {
  const sql = `
    INSERT INTO dim_dashboard_metric_catalog (
      screen_code, screen_name, metric_code, metric_name, metric_group, unit,
      time_grain, entity_grain, data_category, metric_definition,
      recommended_source_ids, transform_rule, recommended_table, ai_usage, collection_query
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON DUPLICATE KEY UPDATE
      screen_name = VALUES(screen_name),
      metric_name = VALUES(metric_name),
      metric_group = VALUES(metric_group),
      unit = VALUES(unit),
      time_grain = VALUES(time_grain),
      entity_grain = VALUES(entity_grain),
      data_category = VALUES(data_category),
      metric_definition = VALUES(metric_definition),
      recommended_source_ids = VALUES(recommended_source_ids),
      transform_rule = VALUES(transform_rule),
      recommended_table = VALUES(recommended_table),
      ai_usage = VALUES(ai_usage),
      collection_query = VALUES(collection_query),
      updated_at = CURRENT_TIMESTAMP
  `;

  for (const screen of screens) {
    for (const metric of screen.metrics) {
      await conn.execute(sql, [
        screen.screen_code,
        screen.screen_name,
        metric.metric_code,
        metric.name,
        screen.screen_name,
        metric.unit || null,
        'day',
        entityByScreen[screen.screen_code] || 'national',
        categoryByScreen[screen.screen_code] || 'dashboard',
        `${screen.screen_name}：${metric.name}`,
        jsonParam(metric.source_ids || []),
        '外部行业基准用于校验和解释，企业实时值仍由内部事实表/ADS层生成。',
        'fact_industry_metric_observation',
        '用于AI洞察中的行业基准、异常解释、来源可信度提示。',
        metric.query || null
      ]);
    }
  }
}

async function upsertObservations(conn, observations) {
  const sql = `
    INSERT INTO fact_industry_metric_observation (
      metric_code, observed_at, period_start, period_end, region_code, product_code,
      entity_code, metric_value, metric_text, unit, source_id, source_url,
      confidence_score, raw_payload
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON DUPLICATE KEY UPDATE
      metric_value = VALUES(metric_value),
      metric_text = VALUES(metric_text),
      unit = VALUES(unit),
      source_url = VALUES(source_url),
      confidence_score = VALUES(confidence_score),
      raw_payload = VALUES(raw_payload),
      updated_at = CURRENT_TIMESTAMP
  `;

  for (const item of observations) {
    await conn.execute(sql, [
      item.metric_code,
      toDateTime(item.observed_at),
      item.period_start ? `${item.period_start} 00:00:00` : null,
      item.period_end ? `${item.period_end} 23:59:59` : null,
      item.region_code || null,
      item.product_code || null,
      item.entity_code || null,
      typeof item.value === 'number' ? item.value : null,
      typeof item.value === 'number' ? null : String(item.value),
      item.unit || null,
      item.source_id,
      item.source_url || null,
      item.confidence_score || 85,
      jsonParam(item)
    ]);
  }
}

async function upsertCollectionTasks(conn, screens) {
  const sql = `
    INSERT INTO dim_collection_task (
      task_code, metric_code, task_name, collection_method, firecrawl_query,
      target_url, extraction_schema, schedule_text, task_status
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON DUPLICATE KEY UPDATE
      task_name = VALUES(task_name),
      collection_method = VALUES(collection_method),
      firecrawl_query = VALUES(firecrawl_query),
      target_url = VALUES(target_url),
      extraction_schema = VALUES(extraction_schema),
      schedule_text = VALUES(schedule_text),
      task_status = VALUES(task_status),
      updated_at = CURRENT_TIMESTAMP
  `;

  for (const screen of screens) {
    for (const metric of screen.metrics) {
      if (!metric.query) continue;
      const schema = {
        type: 'object',
        properties: {
          metric_name: { type: 'string' },
          observed_at: { type: 'string' },
          value: { type: ['number', 'string', 'null'] },
          unit: { type: ['string', 'null'] },
          source_title: { type: 'string' },
          source_url: { type: 'string' },
          note: { type: 'string' }
        }
      };

      await conn.execute(sql, [
        `${metric.metric_code}_firecrawl`,
        metric.metric_code,
        `采集：${screen.screen_name}-${metric.name}`,
        'firecrawl_search',
        metric.query,
        null,
        jsonParam(schema),
        'manual',
        'active'
      ]);
    }
  }
}

async function main() {
  const dataset = JSON.parse(fs.readFileSync(datasetPath, 'utf8'));
  const metricCount = (dataset.screens || []).reduce((sum, screen) => sum + (screen.metrics || []).length, 0);
  const taskCount = (dataset.screens || []).reduce(
    (sum, screen) => sum + (screen.metrics || []).filter((metric) => metric.query).length,
    0
  );

  if (process.argv.includes('--dry-run')) {
    console.log(`Dry run: ${dataset.sources.length} sources, ${metricCount} metrics, ${dataset.industry_observations.length} observations, ${taskCount} collection tasks.`);
    return;
  }

  const pool = getPool();
  const conn = await pool.getConnection();

  try {
    await conn.beginTransaction();
    await upsertSources(conn, dataset.sources || []);
    await upsertMetricCatalog(conn, dataset.screens || []);
    await upsertObservations(conn, dataset.industry_observations || []);
    await upsertCollectionTasks(conn, dataset.screens || []);
    await conn.commit();

    console.log(`Imported ${dataset.sources.length} sources, ${metricCount} metrics, ${dataset.industry_observations.length} observations.`);
  } catch (error) {
    await conn.rollback();
    throw error;
  } finally {
    conn.release();
    await pool.end();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
