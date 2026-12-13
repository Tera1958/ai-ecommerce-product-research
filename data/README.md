# 数据集说明

本目录存放选品过程中从亚马逊美国站（amazon.com）和 1688 国内版（1688.com）公开页面采集并结构化的数据，采集时间为 **2026 年 11 月 26 日前后**。所有数据仅用于课程研究与复核，不含登录后数据或买家个人信息。

## 采集方式与通用约定

- 榜单、搜索结果、商品详情、评论与 1688 页面通过浏览器访问公开页面后解析得到；搜索补全来自亚马逊公开建议接口：
  `https://completion.amazon.com/api/2017/suggestions?mid=ATVPDKIKX0DER&language=en_US&alias=aps&prefix=<关键词>`
- 价格、评分、评论数、销量等保留页面展示的**原始字符串**（如 `"$23.79"`、`"4.6 out of 5 stars"`、`"(514)"`），统计时再用脚本解析为数值；缺失值为 `null`。
- 每个榜单 / 搜索文件顶层带有 `source`（原始 URL）、`marketplace`、`keyword` / `category`、`count` 等元信息。
- 采集为**单时间点、单页截面**：每个搜索词取第一页约 48 条，不代表整个品类的全部商品，也不代表长期趋势。

## 文件清单

| 文件 | 来源 | 样本量 | 主要字段 / 内容 |
| --- | --- | --- | --- |
| `bsr_pet_supplies_overall.json` | 亚马逊宠物用品总畅销榜 | 30 | `rank, title, asin, link, price, rating, ratings` |
| `new_releases_pet_supplies.json` | 亚马逊宠物用品新品热卖榜 | 30 | 同上 |
| `autocomplete_keywords.json` | 亚马逊搜索补全接口 | 8 组种子词 | `{种子词: [补全词, ...]}`，含 `for large dogs`、`large breed` 等长尾需求 |
| `search_self_moving_dog_toy.json` | 搜索 `self moving dog toy` | 48 | `asin, title, link, price, rating, reviews, sponsored, badge` |
| `search_dog_puzzle_toy.json` | 搜索 `dog puzzle toy` | 48 | 同上 |
| `search_snuffle_mat_large.json` | 搜索 `snuffle mat for large dogs` | 48 | 同上 |
| `product_B0CK87K3TT_facts.json` | YOPSI 商品详情（ASIN `B0CK87K3TT`） | 1 | `brand, price, rating, reviewCount, bullets, overview` |
| `reviews_awoof_1star.json` | AWOOF（`B07N1JYYCW`）低分评论样本 | 8 | `star, title, body` |
| `reviews_awoof_top.json` | AWOOF 顶部评论采集 | 0 | 本次页面结构下未解析到评论（`reviews: []`），实际评论证据以 `reviews_awoof_1star.json` 和 `../screenshots/amz_awoof_*.png` 为准 |
| `sourcing_1688_search.json` | 1688 搜索“宠物嗅闻垫” | 45 | `company, title, offerUrl, price, sales, repeatRate, isAd` |
| `sourcing_offer_760202901947.json` | 尚全优毛毡商品 / 工厂详情（offer `760202901947`） | 1 | `mainPrice, skus(36 个规格), params` |
| `sourcing_suppliers_comparison.json` | 两家代表工厂人工核对结果 | 2 | 年限、MOQ、价格、履约率、好评率、回头率、定制 / 代发服务等 |

## 关键统计口径

报告中的赛道对比由三个 `search_*.json` 计算，口径如下：

- **价格中位数 / 均值**：解析 `price` 中的数字；广告位与自然位都保留在样本内，`sponsored` 字段可用于区分。
- **评论中位数**：解析 `reviews` 中的整数（亚马逊页面展示的评分数量）。
- **低评论商品占比**：评论数不超过 600 的商品数 / 样本数；阈值 600 是本研究为区分“新品 / 低评论链接”设定的分析口径，不是平台官方分类。
- **高价位低评论商品**：同时满足评论数 ≤ 600 且价格 ≥ 26 美元的商品，用于观察“新品能否支撑较高价格”。
- 评分均值基于有评分的商品计算；不同文件的有效价格 / 评分数量可能略少于 48（部分商品缺价或未评分）。

## 使用局限

1. **截面与首页偏差**：只反映采集当时、搜索第一页和榜单前 30 名，排序受亚马逊个性化、广告和库存影响。
2. **评论数不是真实销量**：评论 / 评分数量只能作为销量与链接积累时间的代理指标；仅少数商品展示 `1K+ bought in past month` 等口径，无法统一比较。
3. **评论样本有选择偏差**：`reviews_awoof_1star.json` 是主动选取的低分评论，用于识别痛点，不能代表整体评分分布；整体星级与评论总量以截图中的页面信息为准（AWOOF 约 21,980 条、4.2 星）。
4. **1688 字段为商家展示值**：销量、回头率、履约率等可能为区间或平台统计口径；两家工厂（尚全优、创实纺织）是结合匹配度做的**目的抽样深核**，不是对 45 家供应商的打分排名。
5. **时效性**：价格、MOQ、工厂资质、商品评分与评论都会变化，采购前需要以最新页面、样品和合同为准。
6. **不含运营数据**：没有广告、流量、转化、利润、ACOS/CPC 等开店后数据，本目录不提供也不推算这些指标。

## 配套证据

- 页面截图：`../screenshots/`（榜单、搜索补全、搜索结果、商品详情、评论、1688 搜索与工厂页、方法论仓库）。
- 统计图表：`../charts/`，由 `../charts/make_charts.py` 读取本目录 JSON 生成。
- 报告引用与图注：`../docs/report.md`。
