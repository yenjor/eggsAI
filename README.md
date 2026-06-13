# AI 蛋品交易中心 Demo

这个版本在原静态大屏基础上增加了 MySQL 数据层、Node API 和 AI 经营洞察接口。页面仍可直接静态展示；通过 `npm start` 打开时，会优先从接口读取数据。

## 启动

```bash
npm install
copy .env.example .env
npm start
```

访问：

```text
http://localhost:3000
```

## MySQL 初始化

编辑 `.env` 中的数据库账号后执行：

```bash
npm run db:industry -- --dry-run
npm run db:setup
npm run db:industry
```

脚本会执行：

- `sql/schema.sql`：维度表、事实表、ADS 大屏表、AI 洞察缓存表
- `sql/seed.sql`：总览驾驶舱演示数据
- `data/industry/egg_dashboard_industry_data.json`：大屏指标字典、行业来源、公开基准观测值和 Firecrawl 采集任务

如果 MySQL 未配置或连接失败，接口会返回内置 fallback 数据，页面不会空白。

## API

```text
GET /health
GET /api/dashboard/overview
GET /api/ai/insights?screen=overview
```

`/api/ai/insights` 默认使用规则引擎生成经营建议。配置 `OPENAI_API_KEY` 后，会调用 OpenAI Responses API；失败时自动回退到规则洞察。

## 当前已接入页面

- `index.html` 总览驾驶舱：KPI、API 调用趋势、蛋价走势、景气仪表盘、价格预测、实时交易、预警事件、AI 经营建议

03-10 分屏可以继续沿用同一模式扩展：每个屏幕增加一个 `screen_code`，在 `ads_dashboard_metric`、`ads_chart_point` 等 ADS 表中按屏幕写入聚合数据，再增加对应 API。

## 行业数据采集

结构化数据入口：

- `data/industry/egg_dashboard_industry_data.json`
- `docs/industry-data-collection.md`

Firecrawl CLI 当前需要先登录：

```bash
npx -y firecrawl-cli@1.19.6 login --browser
npx -y firecrawl-cli@1.19.6 --status
```
