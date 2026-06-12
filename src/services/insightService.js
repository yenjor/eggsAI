function metricValue(context, code) {
  const metric = context.metrics.find((item) => item.code === code);
  return metric ? Number(metric.value) : null;
}

function buildRuleBasedInsights(context) {
  const price = metricValue(context, 'national_price');
  const warningCount = metricValue(context, 'warning_count');
  const inventoryDays = metricValue(context, 'inventory_days');
  const forecast = context.charts.forecast || [];
  const forecastLast = forecast.length ? Number(forecast[forecast.length - 1].value) : price;
  const forecastChange = price && forecastLast ? Number((forecastLast - price).toFixed(2)) : 0;
  const redWarning = context.warnings.find((item) => item.level === 'red');

  const actions = [];
  if (forecastChange > 0.25) actions.push('未来7天预测均价上行，建议提前锁定主销区保供合同并提高调拨优先级。');
  if (inventoryDays != null && inventoryDays < 20) actions.push('库存保障天数偏低，建议按交易中心补足安全库存并滚动复核在途量。');
  if (warningCount != null && warningCount >= 10) actions.push('预警事件数量较高，建议把高价、供应、运输三类事件进入同一处置看板。');
  if (!actions.length) actions.push('当前核心指标处于可控区间，建议保持价格、库存、运输履约的小时级巡检。');

  const risks = [];
  if (redWarning) risks.push(`${redWarning.title}：${redWarning.description}`);
  if (forecastChange > 0) risks.push(`预测均价较当前高 ${forecastChange.toFixed(2)} 元/斤，需关注终端价格传导。`);
  if (!risks.length) risks.push('暂无明显红色风险，主要风险来自外部天气、饲料成本和区域补货节奏。');

  return {
    provider: 'rules',
    model: 'deterministic-dashboard-rules',
    generatedAt: new Date().toISOString(),
    summary: `当前全国均价 ${price ?? '-'} 元/斤，库存保障 ${inventoryDays ?? '-'} 天，开放预警 ${warningCount ?? '-'} 起。`,
    actions: actions.slice(0, 3),
    risks: risks.slice(0, 3),
    confidence: context.meta.qualityScore || 90
  };
}

function extractTextFromResponse(body) {
  if (body.output_text) return body.output_text;
  const chunks = [];
  for (const item of body.output || []) {
    for (const content of item.content || []) {
      if (content.text) chunks.push(content.text);
    }
  }
  return chunks.join('\n').trim();
}

function parseJsonBlock(text) {
  try {
    return JSON.parse(text);
  } catch {
    const match = text.match(/\{[\s\S]*\}/);
    if (!match) return null;
    try {
      return JSON.parse(match[0]);
    } catch {
      return null;
    }
  }
}

async function buildOpenAIInsights(context, fallback) {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey) return fallback;

  const model = process.env.OPENAI_MODEL || 'gpt-4.1-mini';
  const compactContext = {
    refreshedAt: context.meta.refreshedAt,
    qualityScore: context.meta.qualityScore,
    metrics: context.metrics,
    forecast: context.charts.forecast,
    warnings: context.warnings,
    tradeTicker: context.tradeTicker.slice(0, 5)
  };

  const response = await fetch('https://api.openai.com/v1/responses', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${apiKey}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      model,
      max_output_tokens: 700,
      input: [
        {
          role: 'developer',
          content: '你是蛋品交易中心的经营分析助手。只输出 JSON，不输出 Markdown。JSON 字段为 summary, actions, risks, confidence。actions 和 risks 分别是中文字符串数组，最多3条。'
        },
        {
          role: 'user',
          content: JSON.stringify(compactContext)
        }
      ]
    })
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`OpenAI API error ${response.status}: ${text.slice(0, 180)}`);
  }

  const body = await response.json();
  const text = extractTextFromResponse(body);
  const parsed = parseJsonBlock(text);
  if (!parsed) {
    return {
      ...fallback,
      provider: 'openai',
      model,
      generatedAt: new Date().toISOString(),
      summary: text || fallback.summary
    };
  }

  return {
    provider: 'openai',
    model,
    generatedAt: new Date().toISOString(),
    summary: parsed.summary || fallback.summary,
    actions: Array.isArray(parsed.actions) ? parsed.actions.slice(0, 3) : fallback.actions,
    risks: Array.isArray(parsed.risks) ? parsed.risks.slice(0, 3) : fallback.risks,
    confidence: Number(parsed.confidence || fallback.confidence)
  };
}

async function getInsights(context) {
  const fallback = buildRuleBasedInsights(context);
  try {
    return await buildOpenAIInsights(context, fallback);
  } catch (error) {
    return {
      ...fallback,
      provider: 'rules',
      aiError: error.message
    };
  }
}

module.exports = { getInsights };
