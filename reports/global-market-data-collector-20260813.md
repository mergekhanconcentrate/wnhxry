# global-market-data-collector 数据源与调用路径报告

## 1. 报告结论

截至 2026 年 8 月 13 日，本 Skill 的来源目录包含 113 个唯一 URL；其中 47 个已配置 Provider 的健康地址均已在浏览器中打开。此前 95 个目录 URL 已于 2026 年 8 月 12 日完成全量渲染浏览器审计，之后新增的 18 个市场/信息/披露页面已完成动态页面复核。

因此，当前结论不是“每个 URL 都是实时行情接口”，而是：

- 路由清单中的数据展示页，均有浏览器可达性证据；动态页面已按等待渲染后的结果判断。
- 真正用于数值提取的页面，必须显示数值、时间/状态或明确延迟标签。
- 官方首页、指数方法论、成分股目录、API 文档和数据门户，只能承担身份、口径、成分、收盘、会话或接口说明职责。
- `blocked`、Cloudflare、登录墙、超时和空表不会被当作“零值”；路由器会保留失败尝试并切换兼容备用源。

## 2. 数据能力分类

| 能力 | 输出内容 | 当前主要数据形态 |
|---|---|---|
| `headline_index` | 国家/区域核心指数、点位、涨跌、区间、交易状态 | 数值表、数值卡片、官方指数页 |
| `sector_breadth` | 板块表现、行业涨跌、上涨/下跌家数、分散度 | 行业表、板块表；热力图仅作视觉证据 |
| `market_status` | 开盘、收盘、盘中、竞价、休市、暂停、最后更新时间 | 交易所状态页、指数页 |
| `cross_asset_context` | 利率、收益率、汇率、商品、波动率、股指期货 | 官方统计门户、官方交易所/指数页、公开期货页 |
| `constituent_metadata` | 指数成分、权重、方法论、指数身份 | 指数所有者或交易所元数据页 |
| `china_enrichment` | 中国 A 股专业行情、板块、资金、研报、公告等扩展 | 委托 `a-stock-data`，不重复实现其内部适配器 |
| `security_quote` | 指定交易所个股价格、涨跌、成交量、市场状态和延迟 | 个股详情页、交易所证券价目表 |
| `market_news` | 带发布者、作者/来源、发布时间和 URL 的新闻条目 | Yahoo Finance、Investing.com 新闻流 |
| `filing_disclosure` | 监管申报、交易所公告、公司披露、文件标识 | SEC EDGAR、CNINFO、HKEXnews、EDINET、DART、SEDAR+、BSE、ASX |
| `financial_statement` | 资产负债表、利润表、现金流、财务期间和币种 | 正式披露优先；聚合财务页仅作便利展示 |
| `analyst_estimate` | 评级、目标价、共识、预测期间、覆盖数、更新时间 | Yahoo Finance 分析页或有授权的估计服务 |
| `source_audit` | URL 可达性、页面角色、延迟、权限、失败类型、来源链 | 浏览器审计、健康检查、来源治理记录 |

## 3. 当前真实可用数据源

### 3.1 全球与美国

| 来源 | 可提供 | 当前结论 |
|---|---|---|
| TradingView All Indices | 全球指数、板块/市场概览、状态 | 浏览器渲染 2 表、约 460 个数值；可作全球首选公开展示 |
| Investing.com World Indices | 全球指数 | 动态等待后渲染 83 表、约 2567 个数值；保留网站延迟标签 |
| TradingView Futures | 全球股指期货、利率、商品等期货概览 | 浏览器渲染 2 表、约 558 个数值；不得替代现金指数 |
| Yahoo Finance World Indices | 全球指数 | 渲染 1 表、约 484 个数值；此前异常来自短等待/网络探测，不是当前页面不可达 |
| Yahoo Finance Sectors | 美国行业表现 | 渲染 1 表、约 186 个数值 |
| Yahoo Finance AAPL | 个股、新闻、财务、分析 | 个股新闻、财务和分析页面均可读；页面会显示 At close/Overnight 等会话标签 |
| S&P DJI | S&P 500 身份、方法论、部分数值/历史 | 页面可达并显示指数身份；实时数值以具体数据表/授权产品为准 |
| Nasdaq Indexes | Nasdaq Composite、关键统计、行业拆分 | 渲染 8 表，显示 2026-08-12 数据和点位 |
| NYSE | 交易市场状态和市场说明 | 渲染 3 表，适合市场状态/交易规则核验 |
| SEC EDGAR | 美国公司正式申报和财报依据 | Apple 实体页显示 10-Q、8-K、144 等正式文件 |
| FRED / ECB Data Portal | 宏观、利率、汇率、统计序列 | 数据门户可达；具体系列必须打开带期间/单位/发布时间的页面 |

### 3.2 中国大陆、香港、台湾

| 来源 | 可提供 | 当前结论 |
|---|---|---|
| 东方财富指数中心 | 沪深指数、板块、概念、地域、热力图 | 多个页面渲染数值表；个股 `sz000001.html` 显示平安银行 2026-08-13 交易中状态和价格 |
| 同花顺指数/板块 | 中国指数、行业、概念 | 既有浏览器审计通过；部分静态探测会失败，须以渲染页为准 |
| 上交所 / 深交所 | 官方市场、指数、成分、披露入口 | 官方首页可达；首页不等于实时数值表，具体数据页需单独打开 |
| CNINFO | 中国上市公司公告、财报披露入口 | 渲染 7 表、约 280 个数值；适合正式公告和财报核验 |
| a-stock-data | 中国 A 股专业扩展 | 作为独立 Skill 委托；覆盖行情、研报、资金、公告、板块、ETF/期权等专业能力 |
| AASTOCKS | 香港指数、行业表现 | 渲染表格通过，适合作为公开展示和交叉核验 |
| 恒生指数公司 | HSI/HSCEI/HSTECH 身份、指数值和成分 | 具体 HSI 页面此前渲染 8 表；总目录页面可能只显示筛选器/元数据 |
| HKEX | 港股证券价格和交易所入口 | 官方页面可达；需具体证券价目页才可当数值来源 |
| HKEXnews | 港股公司公告、业绩公告、财报、招股及文件 | 最新公司披露页显示发布时间、股票代码、公司、分类、标题和文件链接；Title Search 支持按公司、日期和分类检索 |
| Taiwan Index Plus | 台湾加权及 TIP 指数 | 渲染 13 表、约 67 个数值 |
| TWSE | TAIEX 5 秒指数、官方口径与授权说明 | 页面可达；部分页面更偏授权/定义，数值使用以具体可见表格为准 |

### 3.3 日本、韩国

| 来源 | 可提供 | 当前结论 |
|---|---|---|
| JPX | TOPIX、日股指数、交易状态、成分 | 渲染 15 表、约 783 个数值 |
| Nikkei Indexes | Nikkei 225 与指数身份 | 页面显示 2026-08-13 15:22、68,371.60、+1.26% |
| EDINET | 日本证券报告、半年度/季度报告、大股东与临时报告 | 金融厅官方检索页可用，支持按提交人/证券代码/文件类别和期间查询 |
| KRX Data | 韩国官方指数、成分和市场数据 | 渲染 5 表，并显示 KOSPI/KRX 指数数据 |
| Naver Finance | KOSPI/KOSDAQ、行业、个股 | KOSPI 页面渲染 1 表、约 190 数值；Samsung 个股页面此前显示实时标签 |
| DART | 韩国上市公司公告与 XBRL 财报 | 官方英文 DART 已验证；英文披露是自愿翻译，法律细节应回查韩文原件 |

### 3.4 印度、澳大利亚、东南亚

| 来源 | 可提供 | 当前结论 |
|---|---|---|
| NSE India | NIFTY、印度指数、行业/市场状态 | 渲染 2 表、约 1765 数值，显示 Streaming 与 IST 时间 |
| BSE India | SENSEX、市场入口、公告 | 首页渲染；公告页渲染 5 表、约 1014 数值 |
| ASX | 澳洲指数定义、市场入口、公告 | 入口可达；部分页面首屏只有目录，具体公告/指数数据需继续展开 |
| Market Index Australia | ASX 指数和行业 | 页面可达，动态内容可能需更长等待；此前完整审计确认其数值角色 |
| SGX | 新加坡证券价格、指数市场入口 | 证券价页渲染 1 表、约 583 数值，并明确“last sale price delayed by 2 minutes” |
| SET Thailand | SET 指数、行业、市场状态 | 渲染 SET 1,617.25、涨跌、成交额、成交量和 2026-08-13 13:24:41 更新时间 |
| Bursa Malaysia | 马来西亚官方市场状态/指数核验 | 页面可达，但当前会话不稳定；当前数值主路由使用 Investing KLCI |
| Investing KLCI | 马来西亚 KLCI | 渲染 12 表、约 341 数值，显示 1,735.98、-0.32%、Delayed Data |
| IDX Indonesia | 印尼官方指数汇总 | 当前 `Index Summary` 渲染 1 表、约 92 数值，显示 2026-08-13 13:20 WIB；遇 Cloudflare 时降级 |
| Investing JKSE | 印尼综合指数 | 渲染 12 表、约 340 数值，显示 6,298.34、-1.18%、Delayed Data |

### 3.5 加拿大、欧洲、巴西

| 来源 | 可提供 | 当前结论 |
|---|---|---|
| TMX Money | S&P/TSX Composite、成分和行业 | 渲染 TSX 1 表、约 105 数值；显示 Last Trade、Last updated 和延迟/收盘状态 |
| SEDAR+ | 加拿大上市公司公开文件与归档 | 官方门户支持发行人文件检索；应保留文件日期和具体文件 URL |
| LSE FTSE Indices | FTSE 100/250/350 等 | 延长等待后渲染 3 表、约 101 数值 |
| Euronext | 欧洲指数目录、指数值和交易状态 | 渲染 4 表、约 394 数值 |
| Deutsche Börse | DAX、Xetra 状态和历史 | DAX 页面渲染 4 表，显示 Xetra Realtime/最后状态 |
| SIX Switzerland | 瑞士指数定义和验证 | 官方入口偏元数据；数值使用 TradingView/具体 SIX 表面时需再次确认 |
| B3 | 巴西指数目录、成分和方法论 | 当前 B3 页面是 Broad Indexes 目录，不默认当实时 IBOV 数值源 |
| Investing IBOV | 巴西 Bovespa/IBOV | 渲染 13 表、约 346 数值，显示 167,491、收盘日期和变动 |

## 4. Provider 调用路径

统一入口是 `scripts/resolve_provider_route.py`。调用格式：

```text
python global-market-data-collector/scripts/resolve_provider_route.py <capability> <region> --json
```

示例：

```text
python global-market-data-collector/scripts/resolve_provider_route.py headline_index US --json
python global-market-data-collector/scripts/resolve_provider_route.py headline_index DE --json
python global-market-data-collector/scripts/resolve_provider_route.py security_quote CN --json
python global-market-data-collector/scripts/resolve_provider_route.py market_news GLOBAL --json
python global-market-data-collector/scripts/resolve_provider_route.py filing_disclosure US --json
python global-market-data-collector/scripts/resolve_provider_route.py financial_statement US --json
python global-market-data-collector/scripts/resolve_provider_route.py analyst_estimate GLOBAL --json
```

### 路由优先级

| 区域 | 主要路径 |
|---|---|
| CN/HK/TW | 官方交易所/指数所有者；CN 个股东方财富；CN 公告/财报 CNINFO；HK 公告/财报 HKEXnews；专业 A 股字段委托 `a-stock-data` |
| US/CA | S&P/Nasdaq/NYSE/TMX；个股/新闻/财务/分析 Yahoo 或 Investing；美国正式文件 SEC、加拿大正式文件 SEDAR+ |
| EU/UK/DE/CH | Deutsche Börse、Euronext、LSE；全球个股/新闻/财务/分析显示页作备用 |
| JP/KR | JPX、Nikkei、KRX、Naver；日本披露 EDINET、韩国披露 DART；个股 Naver/Yahoo/Investing 视符号覆盖切换 |
| IN/SG/TH/MY/ID | NSE、BSE、SGX、SET；马来西亚 KLCI/印尼 JKSE 使用已验证 Investing 数值页，官方 Bursa/IDX 作核验或备用 |
| AU/BR | Market Index/ASX；IBOV 使用 Investing，B3 负责官方目录/成分/定义 |
| GLOBAL | TradingView + Investing World Indices；宏观与跨资产接 FRED、ECB、Cboe、官方门户 |

路由器会过滤不匹配区域和不支持该 capability 的 Provider，并把同一来源的不同页面视为同一来源链，避免错误地把两个聚合页面当成独立确认。

## 5. 失败与降级规则

1. 只重试一次临时超时、网络失败和明确的 429/5xx。
2. CAPTCHA、Cloudflare、403、登录墙、空表和身份不匹配不重复轰炸，直接进入任务级冷却并切换兼容来源。
3. 保留 `source_attempts`：Provider、URL、状态、表格行数、市场时间、原始延迟标签和错误码。
4. 不把延迟页面称为实时，不把收盘值称为盘中，不把指数/ETF/期货替换成个股。
5. 新闻、披露、财报和分析师预期使用信息项结构，不强行塞进数值快照；分析师评级和目标价不自动转换为投资建议。

## 6. 已验证但不是默认行情源的页面

以下页面可达或曾经浏览器可见，但主要承担元数据/口径/方法论/接口说明：ICE、LSEG Russell、CME Equity Index Products、Cboe VIX 入口、FRED/World Bank/IMF/ECB/Eurostat/OECD/BIS 数据门户、IEA、LME、LBMA、New York Fed、B3 指数目录、ASX 指数入口、SIX 指数入口，以及 Massive、Twelve Data、Alpha Vantage、Finnhub、Financial Modeling Prep、Nasdaq Data Link 的 API 文档。未有授权的具体 endpoint 返回前，不视为实时数据源。

## 7. 验证与发布结果

- 47 个 Provider 健康 URL：浏览器复核完成。
- 18 个新增动态/信息/披露页：浏览器补测完成。
- 历史 95 个目录页：此前全量浏览器审计完成。
- Provider manifest：12 个 capability，通过。
- 自动化测试：42/42 通过。
- 发布包：`dist/global-market-data-collector.zip` 已重建并通过一致性校验。
- 备份：`archive/documentation/history/20260813-market-capability-expansion/pre-expansion-core-files.zip`。

## 8. 使用时的准确表述

推荐说法是“浏览器当前可见的公开展示数据”“官方披露页面”“延迟公开报价”或“用于交叉核验的官方页面”。不要笼统说“所有来源都是实时 API”，因为公开网页的延迟、权限、覆盖和再分发权利取决于具体交易所、证券、时间和账户授权。

## 9. 安装与运行依赖

- **直接安装即可使用核心 Skill。** 安装 `dist/global-market-data-collector.zip`，或安装同名 Skill 目录，即可让支持 Skill 的 Agent 读取 `SKILL.md`、路由清单和来源目录。
- **不依赖第三方本地程序。** 核心工作流没有 Node.js 包、Python 包、数据库、浏览器驱动或原生二进制依赖。
- **浏览器能力是实时公开网页采集的运行条件。** Agent 需要具备渲染浏览器或同等、合规的网页访问能力；没有浏览器时仍可使用官方下载、公开文档接口或静态语义页面，但必须说明覆盖和时效下降。
- **Python 是可选的。** 只有在执行本仓库的路由、健康检查、快照校验和单元测试脚本时，才需要 Python 3.10+；脚本仅使用标准库。单纯调用 Skill 的 Markdown 工作流不依赖 Python。
- **`a-stock-data` 是可选的独立 Skill。** 只有请求中国 A 股的专业字段（例如逐笔、盘口、资金流、龙虎榜、涨停池、专属研报/筛选）时才需要一并安装；一般全球市场、指数、公告、个股和新闻任务不依赖它。
- **付费/密钥 API 也是可选的。** Massive、Twelve Data、Alpha Vantage、Finnhub、Financial Modeling Prep、Nasdaq Data Link 等仅在用户自行配置密钥、交易所授权与再分发权限后启用；密钥应放在 Agent 环境变量或受管密钥存储中，绝不写入 Skill 文件。


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
