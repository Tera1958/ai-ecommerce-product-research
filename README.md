# 用 Agent 做亚马逊宠物用品店铺选品

> 跨境电商运营期末项目（项目二）：在**尚未开店、没有销量 / 广告 / 盈利数据**的前提下，用 AI Agent 仅依靠公开数据完成一次可复核的选品研究。最终方向收敛到**大型 / 超大尺寸犬用嗅闻垫（snuffle mat for large dogs）**，并在 1688 找到可对接的真实供应商。

- 作者：黄欣芸（2024020296），国际经济与贸易
- 数据采集时间：2026 年 11 月（单页截面数据）
- 报告定稿：见 [`report/`](report/)（PDF / Word）与 Markdown 版 [`docs/report.md`](docs/report.md)
- 答辩 PPT：最终版文件 [`slides/用Agent做亚马逊宠物用品选品.pptx`](slides/用Agent做亚马逊宠物用品选品.pptx)（12 页）；另有[飞书在线版](https://feishu.doubao.com/slides/Y8XEsoOKolszxldYLNtcsDsVnrc)（链接可能需要访问权限）
- 交互页面：[宠物碗出海 · AI Agent 工作流全景](html/pet-agent-workflow.html)（独立单页，需联网加载 CDN）｜[在线演示](https://tera1958.github.io/ai-ecommerce-product-research/html/pet-agent-workflow.html)

## 一句话结论

三条候选赛道里，自动移动玩具评论中位数仅 **58** 条、价格战与质量翻车明显；普通益智玩具评论中位数 **3350** 条、新品难以进入；大型犬嗅闻垫价格中位数 **23.79 美元**、**54%** 样本是评论不超过 600 条的新品，其中 **11** 个售价在 26 美元以上，说明高价位与新品能出单可以并存。结合头部商品差评痛点与低评论赢家的对症卖点，以及 1688 布艺毛毡供应链的低起订量，最终选择大型 / 超大尺寸犬用嗅闻垫作为差异化方向。

> 以上均为公开页面的截面统计，不是销量或利润测算；真实下单、立项与差异化决策仍需人工最终确认。

## 仓库结构

```
.
├── README.md                 项目说明（本文件）
├── AI_USAGE.md               《AI 使用说明》：用了哪些 AI、如何分工与把关
├── requirements.txt          复现图表 / 报告所需 Python 依赖
├── build_report.py           由图表与截图生成 Word 报告的脚本
├── data/
│   ├── README.md             数据集说明：每个 JSON 的来源、字段与局限
│   └── *.json                亚马逊 / 1688 真实采集数据（12 个文件）
├── charts/
│   ├── make_charts.py        三张统计图表的绘图脚本
│   └── chart1~3.png          赛道对比、机会散点、Agent 流程
├── screenshots/              采集过程的真实页面截图（10 张，含图注来源）
├── slides/
│   └── 用Agent做亚马逊宠物用品选品.pptx  答辩 PPT 最终版（12 页）
├── src/
│   ├── fetch_amazon_suggestions.py  复现亚马逊搜索补全接口的小脚本
│   └── docx_to_markdown.py    Word 报告转 Markdown（含图片抽取）
├── docs/
│   ├── report.md             报告 Markdown 版
│   ├── prompts.md            AI Prompt 记录（按研究阶段整理）
│   └── images/               Markdown 报告中的 13 张图片
├── html/
│   └── pet-agent-workflow.html  交互可视化：AI Agent 工作流全景（另一讨论生成的独立页面）
└── report/
    ├── *.pdf                 报告 PDF（含自动目录，25 页）
    └── *.docx                报告 Word 定稿
```

## 研究流程

1. **需求验证**：亚马逊宠物用品总畅销榜、新品热卖榜 + 搜索补全长尾词。
2. **竞争分析**：对 `self moving dog toy`、`dog puzzle toy`、`snuffle mat for large dogs` 各采集一整页 48 条商品，比较价格、评论数、评分、赞助位等。
3. **评论洞察**：分析头部商品 AWOOF（B07N1JYYCW）差评痛点，以及低评论赢家 YOPSI（B0CK87K3TT）的对症卖点。
4. **机会收敛**：用价格 × 评论分布与低评论高价位商品数量判断进入机会，提出差异化方向与风险。
5. **供应链匹配**：1688 搜索“宠物嗅闻垫”得到 45 个供应商，深核尚全优、创实纺织两家的 MOQ、价格、履约与定制能力。
6. **边界与未来链路**：说明数据局限、不能回答的问题，以及开店后再接入广告 / 流量 / 盈利数据的 Agent 全链路设想。

## 交互页面

[`html/pet-agent-workflow.html`](html/pet-agent-workflow.html)（[在线演示](https://tera1958.github.io/ai-ecommerce-product-research/html/pet-agent-workflow.html)）是在另一个讨论中生成的单页可视化《宠物碗出海 · AI Agent 工作流全景》，用 Tailwind + ECharts 展示场景设定、数据层、Agent 流水线、选品漏斗与交互测算等模块。它是独立前端页面（样式与图表库走公网 CDN，需联网打开）；其中经济模型、策略验证等模块属于交互演示，**不代表**本报告基于真实开店数据得到的结论。本项目的数据口径与结论以 [`docs/report.md`](docs/report.md) 和 `report/` 定稿为准。

## 如何复现

```bash
python3 -m pip install -r requirements.txt

# 重新生成三张图表（读取 data/，输出到 charts/）
python3 charts/make_charts.py

# 重新生成 Word 报告（读取 charts/ 与 screenshots/，输出到 report/）
python3 build_report.py

# 把 Word 转成 Markdown（图片抽取到 docs/images/）
python3 src/docx_to_markdown.py "report/用Agent做亚马逊宠物用品选品报告.docx" docs/report.md

# 可选：重新请求亚马逊搜索补全关键词（需要可访问 amazon.com 的网络）
python3 src/fetch_amazon_suggestions.py
```

脚本中的路径均按仓库相对位置解析；中文字体优先使用 macOS 自带的黑体 / 冬青黑体，其他系统可在 `charts/make_charts.py` 的字体候选中替换。

## 数据来源与合规

- 商品、竞品与评论数据来自 **amazon.com** 公开页面；供应链数据来自 **1688.com** 公开页面，采集时间均为 2026 年 11 月。每条搜索 / 榜单 JSON 都保留了原始请求 URL。
- 采集以课程研究为目的，仅访问公开可见信息、控制请求频率，不涉及登录后数据、个人隐私或订单数据；页面版权归原平台及商家所有，请勿用于商业转售或大规模抓取。
- 本项目**不包含**广告花费、流量、ACOS/CPC、利润与单位经济模型：店铺尚未真实经营，这些指标没有真实反馈来源，报告不做虚构推算。
- 方法论参考开源项目 [sealeap-amazon-skills](https://github.com/xjli360/sealeap-amazon-skills) 的证据分级（FACT / ESTIMATE / ASSUMPTION / UNKNOWN）与“人类保留最终闸门”思路；该仓库代码未随本项目二次分发。

## 说明

数据为单时间点、单页截面样本，评论数只是销量的代理指标，结论会随竞品进入、价格变动与平台规则变化。任何真实采购、下单或上架决策，请以最新页面、样品核验和人工判断为准。
