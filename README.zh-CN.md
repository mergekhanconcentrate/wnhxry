# Global-Financial-Data

**当前版本：v2.2.0** — [English README](README.md)

面向 Agent 的全球金融数据 Skill：按市场、能力、时效和数据权利选择来源，统一收集、标准化、交叉核验并输出可审计结果。覆盖全球股票指数、板块、个股、K 线/OHLCV、MA5/10/20、盘口深度、PE/PB/市值、ETF、公司行动、事件信号、研究/业绩材料、期权链、市场新闻、公司披露、财报、分析师预期，以及宏观经济、央行政策利率和官方参考汇率。

本仓库使用 [GNU GPL-3.0](LICENSE)。该许可适用于本仓库的原创代码与文档，不替代任何数据提供商、交易所或新闻发布者的使用、自动化或再分发授权。

它不会把延迟行情描述为实时行情，也不会把公开网页默认为可再分发 API。

## 定位与搭配

`global-financial-data` 是全球和跨市场任务的统一入口。中国 A 股的深度专业字段可选配 [a-stock-data](https://github.com/simonlin1212/a-stock-data/)：

```text
用户请求
  -> global-financial-data
       -> 路由、来源核验、时效/冲突处理、统一报告
       -> a-stock-data（仅在需要 A 股专业字段时）
       -> 全球及区域公开/官方来源
```

全球快照、跨市场比较、宏观与汇率背景、板块宽度和来源审计，从本 Skill 进入。仅涉及 A 股逐笔、盘口、复权 K 线、资金流、筹码、龙虎榜、涨停池等专业字段时，可直接使用 `a-stock-data`。

## 安装

安装 `global-financial-data/` 文件夹，或使用与版本对应的发布包，例如 `dist/global-financial-data-v2.2.0.zip`。核心运行不依赖第三方 Python、Node.js、数据库或浏览器驱动。

实时或最新公开网页数据仍需要宿主 Agent 提供可用浏览器或等价的合规网页访问能力。Python 3.10+ 仅用于运行仓库的检查、路由和测试工具，且只使用标准库。

## 仓库结构

```text
global-financial-data/  # 可安装的运行时 Skill
tests/                  # 仓库回归测试，不打入安装包
tools/                  # 构建和封版检查
.github/workflows/      # GitHub Actions 验证
.gitattributes          # 跨平台 LF 换行规则
reports/                # 历史来源审计证据
archive/                # 本地恢复备份；默认不提交
dist/                   # 可再构建发布包；默认不提交
```

版本变更见 [CHANGELOG.md](CHANGELOG.md)。`dist/` 中的 ZIP 是可再构建产物，建议仅作为 GitHub Release 附件，不提交到源码分支。

## 本地验证与构建

```text
python -m unittest discover -s tests -p "test_*.py" -v
python global-financial-data/scripts/check_provider_manifest.py
python tools/build_release.py
python tools/check_release.py
```

常用路由检查：

```text
python global-financial-data/scripts/resolve_provider_route.py headline_index US --json
python global-financial-data/scripts/resolve_provider_route.py price_bars HK --json
python global-financial-data/scripts/resolve_provider_route.py quote_depth US --json
python global-financial-data/scripts/resolve_provider_route.py corporate_action HK --json
python global-financial-data/scripts/resolve_provider_route.py option_chain US --json
python global-financial-data/scripts/resolve_provider_route.py macro_series GLOBAL --json
python global-financial-data/scripts/healthcheck_providers.py cn.dapanyuntu cn.xueqiu-market --json
```

## 数据边界

- `provider-manifest.json` 定义能力、来源类别、主备顺序、健康检查入口与权利状态。
- **免费默认原则：** 每一项能力都必须先提供无需账号、无需付费的公开/官方/本地计算路径；这条路径可以延迟、仅单交易场所、仅最优买卖价或字段较少，但会如实标注。付费 API、交易所行情和券商接口只在 `authorized_upgrades` 中列出，用户授权后才会调用。
- 浏览器可访问不等于实时、完整、可自动化或可再分发；任务执行时仍需保存显示时间、延迟标签和来源链。
- 宏观、政策利率与参考汇率不是可交易的实时价格。必须保留频率、观测日期、版本/修订状态、计价方向和实际/预测属性。
- 新增自动化或对外分发前，应再次核对具体 Provider 的条款、交易所授权和再分发限制。
- 美股和港股：已路由 K 线/OHLCV、按调整后日线收盘价计算的 MA5/10/20、PE/PB/市值及 ETF 报价。公开页面的延迟与字段范围必须原样保留。
- 美股盘口免费默认：Cboe Book Viewer，范围为 Cboe 各交易场所，不是全美综合盘口；港股盘口免费默认：Yahoo Finance，其后为 AASTOCKS 的公开最优买卖价（depth=1）。完整五/十档是 Nasdaq TotalView、HKEX OMD-C 或券商授权后的可选升级。
- 公司行动与事件：美股优先 SEC EDGAR，港股优先 HKEXnews；覆盖分红、拆并股、回购、增发、业绩、指引、董事会会议、停复牌等已披露事件，并严格区分公告日、生效日、除权日、登记日和派付日。
- 研究与期权：已支持公司业绩材料、展示材料、官方附件和可访问研究材料的索引。美股期权链可使用公开展示页获取行权价、Bid/Ask、成交量、OI 与 IV；港股期权链免费默认使用 HKEX 至少延迟 15 分钟的期权搜寻表（Call/Put、行权价、价格、IV、HV、Delta 等以页面显示为准）。HKEX OMD-D/券商仅用于实时和更完整字段的授权升级。


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
