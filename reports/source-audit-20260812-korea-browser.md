# 韩国网络浏览器来源复核

- 复核时间：2026-08-12
- 网络环境：韩国出口
- 方法：内置浏览器加载并读取渲染后的页面标题、URL、可见文本或 DOM 快照
- 结论边界：`browser_reachable` 只表示页面在浏览器中可打开并有有效页面内容；不代表实时授权、字段完整性或可再分发权。

## 结果

| URL / 来源 | 浏览器结果 | 备注 |
| --- | --- | --- |
| `https://finance.yahoo.com/markets/world-indices/` | `browser_reachable` | 标题为 World Stock Indexes；正文为空但 DOM 快照存在 Yahoo Finance 导航和应用内容。 |
| `https://finance.yahoo.com/sectors/` | `browser_reachable` | 页面渲染出 Yahoo Finance、Sectors、市场行情条目。 |
| `https://q.10jqka.com.cn/gn/` | `browser_reachable` | 概念板块页面渲染出板块列表。 |
| `https://q.10jqka.com.cn/thshy/` | `browser_reachable` | 行业表格渲染出涨跌幅、成交额、净流入和涨跌家数。 |
| `https://q.10jqka.com.cn/zs/` | `browser_reachable` | 指数页面渲染出上证、深证、创业板、沪深 300 等。 |
| `https://site.financialmodelingprep.com/developer/docs` | `browser_reachable` | FMP 文档正文可见；脚本 403 是无状态请求差异。 |
| `https://vip.stock.finance.sina.com.cn/mkt/` | `browser_reachable` | 新浪行情中心页面可打开；页面含旧式脚本/广告内容，抽取前需确认有效表面。 |
| `https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html` | `browser_reachable` | 显示 Euro foreign exchange reference rates 及发布日期/更新说明。 |
| `https://www.lme.com/Market-Data` | `browser_reachable` | LME Market data 页面可见，明确说明实时、延迟和历史数据类别；仍需权限审查。 |
| `https://www.oecd.org/en/data.html` | `browser_reachable` | OECD Data 页面 DOM 可见；正文依赖动态渲染。 |
| `https://www.six-group.com/en/products-services/the-swiss-stock-exchange/market-data/indices.html` | `browser_reachable` | 重定向至 `https://www.six-group.com/en/market-data/indices.html`，显示 SIX Indices 页面。 |
| `https://www.spglobal.com/spdji/en/indices/equity/sp-500/` | `browser_reachable` | S&P 500 页面显示数值、收益及 As of 日期。 |
| `https://ec.europa.eu/eurostat/web/main/data/database` | `browser_reachable` | Eurostat Database 页面可见。 |
| `https://www.dax-indices.com/` | `browser_reachable_redirect` | 重定向至 `https://stoxx.com/`；使用时需确认具体 DAX 系列页面。 |
| `https://www.imf.org/en/Publications/WEO/weo-database/` | `browser_blocked_or_legacy` | 浏览器确认旧地址最终为 IMF 404；已替换为 `https://data.imf.org/en/datasets/IMF.RES%3AWEO`，新页面标题为 WEO。 |
| `https://www.bursamalaysia.com/market_information/market_statistic/market_indices` | `browser_blocked` | Cloudflare 安全验证页；不绕过，使用兼容备用。 |
| `https://www.idx.co.id/en/market-data/trading-summary/index-summary/` | `browser_blocked` | Cloudflare 安全验证页；不绕过，使用兼容备用。 |

## 解释

此前 Python 探测使用标准库 `urllib`，没有浏览器 Cookie、JavaScript、动态资源等待、TLS 浏览器信任链和站点会话，因此 Yahoo 的握手超时、官方站点的 403、TLS 证书错误不能直接推出“页面不可用”。Skill 现在要求：静态探测与浏览器探测分别记录；两者冲突时，以浏览器页面可用性决定 public-display 路由，但仍保留静态异常作为诊断证据。
