# 蛋品大屏行业数据采集说明

## 当前状态

- Firecrawl CLI 已安装对应 skill，但本机 CLI 未认证，`npx -y firecrawl-cli@1.19.6 --status` 返回 `Not authenticated`。
- 已把 `.firecrawl/` 加入 `.gitignore`，后续抓取证据文件不会污染仓库。
- 已新增 MySQL 行业采集层表：`dim_data_source`、`dim_dashboard_metric_catalog`、`fact_industry_metric_observation`、`dim_collection_task`。
- 已生成结构化数据文件：`data/industry/egg_dashboard_industry_data.json`。

## 数据分层

1. `demo_value`

   当前大屏页面里的演示值，来自前端静态文件或 fallback 数据。它用于视觉和流程演示，不应直接视为真实行业结果。

2. `industry_observations`

   已从公开来源核到的行业基准值，例如农业农村部鸡蛋批发均价、商务预报周均价、国家统计局年度禽蛋产量。

3. `enterprise_platform`

   只能来自企业内部系统的数据，例如交易额、订单、履约、库存、车辆轨迹、质检批次、扫码量、API 调用、授权客户、数据资产评估。

## 核心公开来源

| source_id | 来源 | 主要覆盖 | 更新频率 |
| --- | --- | --- | --- |
| `moa_daily_wholesale` | 农业农村部农产品批发价格200指数 | 鸡蛋批发均价、农产品价格指数 | 日 |
| `moa_weekly_market` | 农业农村部市场动态 | 周度价格、饲料成本、供需趋势 | 周 |
| `nbs_annual_communique` | 国家统计局统计公报 | 全国年度禽蛋产量 | 年 |
| `mofcom_market_weekly` | 商务预报 | 周度农产品价格环比/同比 | 周 |
| `gacc_trade_statistics` | 海关总署统计 | 蛋品进出口、目的地流向 | 月 |
| `samr_food_sampling` | 市场监管总局 | 食品安全抽检、召回与不合格事件 | 周/月 |
| `ndrc_cold_chain_plan` | 冷链物流规划 | 冷链节点、政策目标、基础设施口径 | 政策 |
| `nda_data_factor_policy` | 国家数据局 | 数据要素、可信数据空间、数据资产政策 | 政策 |

## Firecrawl 认证后批量采集

先完成认证：

```bash
npx -y firecrawl-cli@1.19.6 login --browser
npx -y firecrawl-cli@1.19.6 --status
```

验证可抓取：

```bash
New-Item -ItemType Directory -Force -Path .firecrawl | Out-Null
npx -y firecrawl-cli@1.19.6 scrape "https://firecrawl.dev" -o ".firecrawl/install-check.md"
```

建议先跑 6 个高价值查询：

```bash
npx -y firecrawl-cli@1.19.6 search "农业农村部 农产品批发价格200指数 鸡蛋 最新" --scrape --limit 5 --json -o ".firecrawl/search-moa-egg-price.json"
npx -y firecrawl-cli@1.19.6 search "国家统计局 统计公报 禽蛋产量 最新" --scrape --limit 5 --json -o ".firecrawl/search-nbs-egg-output.json"
npx -y firecrawl-cli@1.19.6 search "农业农村部 国内外农产品市场动态 鸡蛋 批发市场周均价" --scrape --limit 5 --json -o ".firecrawl/search-moa-weekly-market.json"
npx -y firecrawl-cli@1.19.6 search "海关总署 0407 0408 蛋品 出口 目的地 数据" --scrape --limit 5 --json -o ".firecrawl/search-gacc-egg-export.json"
npx -y firecrawl-cli@1.19.6 search "市场监管总局 食品安全抽检 鸡蛋 合格 不合格 最新" --scrape --limit 5 --json -o ".firecrawl/search-samr-egg-quality.json"
npx -y firecrawl-cli@1.19.6 search "国家数据局 可信数据空间 数据要素 数据资产 政策" --scrape --limit 5 --json -o ".firecrawl/search-nda-data-factor.json"
```

## MySQL 装载建议

- `dim_data_source` 装来源目录。
- `dim_dashboard_metric_catalog` 装每个大屏的指标字典、定义、来源和 Firecrawl 查询式。
- `fact_industry_metric_observation` 装真实外部观测值；按 `metric_code + observed_at + source_id + region/product/entity` 去重。
- `ads_dashboard_metric` 仍只存大屏展示聚合值；展示值应由内部事实表和外部行业基准加工后写入。

## AI 使用方式

AI 洞察生成时建议输入三块上下文：

- 当前大屏展示值：来自 `ads_dashboard_metric`。
- 行业基准：来自 `fact_industry_metric_observation` 最近一条或同周期均值。
- 来源可信度：来自 `dim_data_source.reliability_level`。

输出时要求 AI 区分“企业内部实时经营变化”和“外部行业基准变化”，避免把公开行业数据误解成平台自身交易数据。
