# Global-Financial-Data v1.0.0 封版审查（2026-08-13）

## 结论

本次 v1.0.0 封版通过。可安装运行时目录为 `global-financial-data/`，与仓库测试、构建工具分离；运行时不依赖第三方 Python、Node.js、浏览器驱动或数据库。Python 3.10+（仅标准库）只用于本仓库的路由、清单、健康检查和测试工具。

没有执行 Git 提交、推送或 GitHub 发布。GitHub 远端仓库已有 GPL-3.0 `LICENSE` 初始提交；该许可证现已同步到本地根目录和安装包。当前本地工作区仍未配置 Git remote。上传源码时应先合并远端 `main` 的初始提交，避免覆盖远端历史。

## 范围与结构

- Runtime Skill：18 个文件；入口为 `global-financial-data/SKILL.md`，版本唯一来源为 `global-financial-data/VERSION`（`v1.0.0`）。
- 能力分类：`headline_index`、`sector_breadth`、`market_status`、`cross_asset_context`、`macro_series`、`fx_reference`、`policy_rate`、`constituent_metadata`、`china_enrichment`、`security_quote`、`market_news`、`filing_disclosure`、`analyst_estimate`、`financial_statement`、`source_audit`。
- Provider manifest：53 个可路由 Provider，支持全球、A 股、港股、台湾、美国、欧洲、日本、韩国、印度、澳洲、东南亚、加拿大、巴西和德国。
- 来源目录：119 个唯一 URL。它包含运行时来源、官方核验入口、文档入口和发现页；不应将所有目录 URL 都理解为“可直接抓取的实时接口”。

## 本次新增与验证

### A 股市场与板块

- `cn.dapanyuntu`：浏览器实际页面显示上证、深证、创业板、科创 50、沪深 300 及市场宽度，页面显示时间为 2026-08-13 15:45；已作为中国市场总览和板块宽度的后备来源。
- `cn.xueqiu-market`：浏览器实际页面显示中国指数和板块榜单；进入“申万行业—半导体”后可看到成分股、价格、涨跌幅、成交量、换手率、市盈率和市值表格；已作为板块宽度与个股行情后备来源。
- 两者的运行时健康入口均在本次静态检查中为 `healthy`。

### 宏观、政策利率与参考汇率

- World Bank：浏览器数据页与公共 JSON 均验证；示例 GDP 增长指标 JSON 返回 HTTP 200 和观测值。
- ECB：浏览器参考汇率页与 `eurofxref-daily.xml` 均验证；XML 返回 HTTP 200。
- IMF DataMapper：浏览器渲染表格可见实际宏观数据；本机直接访问 DataMapper API 返回 403，因此清单把它标注为 `rendered_table`，不是可依赖的公开 API。
- FRED：浏览器序列页可见实际观测值和更新时间。
- BIS 外汇统计与政策利率：浏览器数据集页面验证，作为官方统计/下载路线。

这些系列都是统计、参考或政策数据，不是可交易的实时行情；输出必须保留观测日期、频率、修订版本、币种方向和实际/预测属性。

## 当前网络健康检查

2026-08-13 运行 `healthcheck_providers.py --timeout 8 --workers 6`，53 个 Provider 的静态结果如下。随后已对全部 17 个非 `healthy` Provider 用正常浏览器复核；其目标公开页面均能显示所需数据/披露面，唯 Investing.com 股票新闻入口存在间歇性 Cloudflare 验证页。因此，以下表格是传输层诊断，不是最终可用性结论：

| 状态 | 数量 | 处理方式 |
| --- | ---: | --- |
| `healthy` | 36 | 可作为当前会话的候选来源，仍须在实际任务中验证数据面与时间戳。 |
| `degraded` | 5 | 页面可达但静态 HTML 标记已变化：ASX、SEDAR+、HKEXnews、LSE、SEC EDGAR；优先使用浏览器渲染核验或兼容后备来源。 |
| `blocked` | 7 | 受 403/CAPTCHA 或访问策略限制：S&P DJI、Investing 的全球指数/新闻、Bovespa/KLCI/JKSE 的 Investing 路线、Bursa；不绕过验证，切换来源。 |
| `unavailable` | 5 | 当前静态网络不可达：上交所、TradingView Futures、Yahoo Finance、IDX、EDINET；浏览器结果与静态结果冲突时按浏览器可用性处理，并保留尝试记录。 |

静态探测只检查 HTTP 和页面标记，不等同于实时数据抓取成功。对动态页、会话页、反爬页，应以合规的浏览器渲染检查为准；不能因为脚本被拦截就把来源宣告为永久失效。Investing.com 股票新闻在一轮浏览器检查中显示了带发布时间的新闻流、但随后对相同入口出现 Cloudflare 验证，因此应保留 Yahoo Finance News 作为首选后备并记录该次阻断。

## 验证结果

```text
python global-financial-data/scripts/check_provider_manifest.py
# provider manifest check passed: 15 capabilities

python -m unittest discover -s tests -p "test_*.py" -v
# Ran 47 tests ... OK

python tools/build_release.py
python tools/check_release.py
# release check passed: 18 runtime files, ZIP verified
```

v1.0.0 发布包 `dist/global-financial-data-v1.0.0.zip` 连续两次构建哈希一致，SHA-256 为 `60C41CB35B097A49BF6E6EAE60F108814D0F928C3BF51572BB8D8DCE7B7813DE`。

健康检查已改为默认最多 4 个并发请求；这避免单一慢站使 53 个来源的全量审计串行阻塞，同时保持输出按 Provider ID 稳定排序。路由输出显式携带 `route_role`（`primary`、`fallback` 或 `compatible_additional`），避免调用方从排列顺序推断失败切换语义。安装包使用固定 ZIP 元数据，可对同一源码重复构建出同一哈希。测试覆盖了正常、超时、403、未知 Provider、计数、非法并发度和主备路由角色。

## 发布建议

应提交：`global-financial-data/`、`tests/`、`tools/`、`.github/workflows/validate.yml`、`README.md`、`.gitignore`，以及本报告和其他无敏感信息的审计报告。

不应提交：`dist/`（可再构建 ZIP）、`archive/`（本地恢复快照）、`work/` 和 `handoff/`（运行过程状态）。`.gitignore` 已排除这些目录。

发布包适合附在 GitHub Release；仓库源码应保持为可审计的 Skill、测试和构建工具。仓库已选择 GPL-3.0，因此无需在 MIT 或 Apache-2.0 之间再作选择。GPL-3.0 管理本仓库原创代码和文档的复制、修改与再分发；它不授予任何第三方市场数据的抓取、自动化、再分发或交易所授权。独立 ZIP 已随附许可证；第三方数据权利仍须逐 Provider 审核。


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
