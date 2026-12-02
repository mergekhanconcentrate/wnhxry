# Public Source Catalog

Last reviewed: 2026-08-13. The catalog currently contains 119 unique URLs. The 95 then-current catalog URLs received a full rendered-browser audit on 2026-08-12; subsequent additions were checked individually during the 2026-08-13 expansion. A browser retest of all 17 providers that were `degraded`, `blocked`, or `unavailable` in the same-day static health check found their required public surfaces visible, except that Investing.com security-news can intermittently show a Cloudflare interstitial. The runtime manifest contains 53 provider health URLs. Re-check page availability, delay notices, and terms during every current-data task. Treat this file as routing guidance, not a promise of continued access.

## Source Roles

- `global_primary`: discover cross-market values and outliers.
- `global_backup`: replace a blocked, empty, or stale global discovery source.
- `regional_primary`: obtain the best public local-market observation.
- `regional_backup`: replace a blocked, empty, or stale local source.
- `official_verify`: verify definition, constituents, session state, timestamp, and final close.
- `visual_verify`: inspect leadership and concentration; do not use as the only numeric source.
- `optional_api`: use only when credentials, entitlement, and redistribution terms are understood.

## Default Scope And Runtime Assumptions

When the user says "major indices" without a list, use a concise core that matches the requested regions. For a genuinely global request, start with:

- Mainland China: SSE Composite, CSI 300, Shenzhen Component, and ChiNext; delegate detailed A-share boards to `a-stock-data` when available.
- Hong Kong: Hang Seng Index, Hang Seng China Enterprises Index, and Hang Seng TECH Index; label AASTOCKS industries as provider baskets.
- Taiwan: TAIEX.
- Japan: Nikkei 225, TOPIX, and JPX-Nikkei 400; use TOPIX 17 sectors for a concise view and TOPIX 33 only for detailed requests.
- Korea: KOSPI and KOSDAQ; label Naver industries as provider baskets.
- United States: S&P 500, Nasdaq Composite, Dow Jones Industrial Average, and Russell 2000.
- Euro area and continental Europe: STOXX Europe 600, EURO STOXX 50, DAX, and CAC 40.
- United Kingdom: FTSE 100.
- Canada: S&P/TSX Composite.
- India: Nifty 50 and S&P BSE Sensex.
- Australia: S&P/ASX 200.

Do not force every instrument into a regional or single-market request. State the selected scope before collection so different Agents make the same coverage decision.

Do not claim that different sector taxonomies are directly comparable. Compare direction and breadth in separate labeled groups unless a documented mapping exists. If no same-methodology regional backup exists, report that limitation instead of substituting a different basket silently.

The catalog does not hard-code refresh intervals because they vary by page, entitlement, instrument, and session. Prefer a published interval. Otherwise observe two or more visible updates and record an empirical interval. If neither is possible, set the interval and delay to unknown and lower confidence.

Treat a second website as an independent confirmation only when its feed or publication chain is known to differ. If feed independence is unknown, call it a cross-check, not independent verification.

The URL columns contain several surface types: direct rendered tables, navigation/discovery pages, official definition or close-verification pages, and visual heatmaps. Use a URL for numeric extraction only when its notes identify a rendered value surface and the required values are actually visible. After navigating from an entry page, record the final instrument-specific URL used.

## Runtime Availability Rule

The table role is an intended source class, not a permanent availability
guarantee. Use a listed primary only when the current browser/session exposes
the required value and timestamp. Prefer `official_verify` for identity,
methodology, session state, and final close; promote it to a numeric source
only when it displays a compatible value. On a block, incompatible redirect,
or missing table, record the attempt and use the next compatible fallback.

`scripts/audit_source_catalog.py` is a static transport probe, not a
browser-availability verdict. A static `blocked`, `degraded`, or `unavailable`
result does not demote a source that renders the required public surface in a
normal browser. Preserve both attempts. Browser availability still does not
prove real-time entitlement, extraction completeness, or redistribution rights.

The 2026-08-12 and 2026-08-13 rendered-browser audits are retained under the
repository `reports/` directory. At the v1.0.0 review, all 17 runtime Providers
with a same-day static exception rendered their required public surface; the
only intermittent case was Investing.com stock news, which remains an explicit
browser-only fallback behind Yahoo Finance News. Do not bypass its Cloudflare
challenge.

## Global Discovery

| Role | Source | URL / surface | Extraction notes |
|---|---|---|---|
| global_primary | Investing.com World and Sector Indices | https://www.investing.com/indices/world-indices | Rendered country tables expose last, high, low, change, change percent, and time. Use region/country and sector filters. |
| global_primary | TradingView All Indices | https://www.tradingview.com/markets/indices/quotes-all/ | Rendered table has broad coverage. Exchange delay varies; capture provider/exchange metadata and do not assume zero delay. |
| global_backup | Investing.com Major Indices | https://www.investing.com/indices/major-indices | Shorter major-index list for fast cross-checking. |
| global_backup | Yahoo Finance World Indices | https://finance.yahoo.com/markets/world-indices/ | Use for cross-checking and history; do not depend on undocumented Yahoo endpoints as the sole live source. |
| global_backup | MarketScreener exchanges | https://uk.marketscreener.com/stock-exchange/indexes/ | Global major-index aggregation backup; verify timestamps and do not treat it as an official exchange source. |
| visual_verify | TradingView Stock Heatmap | https://www.tradingview.com/heatmap/stock/ | Record selected universe, grouping, color metric, and period. Read numeric tables separately. |
| visual_verify | TradingView ETF Heatmap | https://www.tradingview.com/heatmap/etf/ | Use to inspect ETF leadership, not to claim official sector-index performance. |

## China, Hong Kong, Taiwan, Japan, And Korea

When a-stock-data is installed, delegate mainland China security- and board-level collection to it once. Use the China browser entries below for standalone fallback, conflict review, or official verification; do not duplicate the same Eastmoney or Tonghuashun collection in parallel.

| Market | Role | URL / surface | Use and caveats |
|---|---|---|---|
| China | regional_primary | https://quote.eastmoney.com/center/hszs.html | Mainland index overview. Wait for JavaScript rows and visible update time. |
| China/global mirror | regional_backup | https://quote.eastmoney.com/center/qqzs.html | Useful Chinese-language global mirror; never replace the local source for a foreign market. |
| China sectors | regional_primary | https://quote.eastmoney.com/center/gridlist.html#industry_board | Industry boards. Confirm the hash-selected tab after rendering. |
| China concepts | regional_primary | https://quote.eastmoney.com/center/gridlist.html#concept_board | Concept boards; classify as provider baskets rather than official industries. |
| China regions | regional_primary | https://quote.eastmoney.com/center/gridlist.html#region_board | Geographic boards. |
| China | regional_backup | https://q.10jqka.com.cn/zs/ | Index tables; traditional paginated pages may have GBK/encoding issues. |
| China sectors | regional_backup | https://q.10jqka.com.cn/thshy/ | Industry table. Slow pagination and switch source on access verification. |
| China concepts | regional_backup | https://q.10jqka.com.cn/gn/ | Concept table. |
| China | regional_backup | https://vip.stock.finance.sina.com.cn/mkt/ | Legacy hash/AJAX market center; use as a third source. |
| China market map | regional_backup | https://dapanyuntu.com/ | Browser-validated on 2026-08-13: rendered Shanghai, Shenzhen, ChiNext, STAR 50, and CSI 300 values with a visible `2026-08-13 15:45` page timestamp, plus market breadth and A-share-map views. Use as a timestamped broad-market cross-check; retain the visible time and do not infer exchange entitlement. |
| China market / Shenwan industries | regional_backup | https://xueqiu.com/hq | Browser-validated on 2026-08-13: rendered major A-share indices, ranks, and a Shenwan-industry entry. A tested Semiconductor industry page exposed constituent code/name, current price, change, YTD, volume, turnover, P/E, dividend yield, and market cap. Use `https://xueqiu.com/hq/detail?market=CN&first_name=0&second_name=2&indCode=S2701&indName=%E5%8D%8A%E5%AF%BC%E4%BD%93` only as the validated example; construct other industry URLs only after navigating from the live menu. |
| China visual | visual_verify | https://quote.eastmoney.com/stockhotmap/ | Inspect concentration; extract numeric sector tables separately. |
| Hong Kong | regional_primary | https://www.aastocks.com/en/stocks/market/index/hk-index.aspx | Local-index overview with displayed update time; inspect the current delay notice. |
| Hong Kong sectors | regional_primary | https://www.aastocks.com/en/stocks/market/industry/industry-performance.aspx | Provider industry performance and constituents. No same-methodology public backup is guaranteed; use global pages only as separately labeled cross-checks. |
| Hong Kong equities | official_verify | https://www.hkex.com.hk/Market-Data/Securities-Prices/Equities?sc_lang=en | Official exchange metadata, market status, statistics, and closes; HKEX is not the methodology owner of the Hang Seng index family. |
| Hong Kong disclosures | official_disclosure | https://www1.hkexnews.hk/listedco/listconews/index/lci.html?lang=en | Browser-validated latest listed-company publications: release time, stock code, issuer, category, headline, and document link. Use `https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=en` for issuer/date/category search. |
| Hang Seng index directory | official_verify | https://www.hsi.com.hk/eng/indexes/all-indexes | Use for index discovery. Open the specific HSI, HSCEI, or HSTECH detail page for current values, constituents, and methodology. |
| Hang Seng Index | official_verify | https://www.hsi.com.hk/eng/indexes/all-indexes/hsi | Index-specific values, constituents, factsheets, and methodology links. |
| Hang Seng China Enterprises Index | official_verify | https://www.hsi.com.hk/eng/indexes/all-indexes/hscei | Index-specific values, constituents, factsheets, and methodology links. |
| Hang Seng TECH Index | official_verify | https://www.hsi.com.hk/eng/indexes/all-indexes/hstech | Index-specific values, constituents, factsheets, and methodology links. |
| Taiwan | regional_primary | https://taiwanindex.com.tw/en/indexes/t00 | Taiwan Index Plus TAIEX page. Capture the displayed timestamp and use TWSE for exchange/session verification. |
| Taiwan | official_verify | https://www.twse.com.tw/en/indices/taiex/mi-5min-indices.html | Official TAIEX and group-index page. Confirm the selected date and visible values; use Taiwan Index Plus if this form-driven surface does not render rows. |
| Japan TOPIX/JPX indices | regional_primary | https://www.jpx.co.jp/english/markets/indices/realvalues/index.html | JPX-published values for JPX-owned or jointly owned series; inspect each delay notice. Do not use JPX as the methodology owner for Nikkei 225. |
| Japan Nikkei indices | official_verify | https://indexes.nikkei.co.jp/en/nkave | Nikkei 225 and other Nikkei-owned index definitions, methodology, and published values. |
| Japan TOPIX | regional_primary | https://quote.jpx.co.jp/jpxhp/main/index.aspx?F=e_real_index&qcode=151&mode=T | JPX-site TOPIX display; the page identifies QUICK or other data providers for chart/value content. Wait for loading text to disappear and do not count it as feed-independent from QUICK-backed sources. |
| Japan disclosures | official_disclosure | https://disclosure2.edinet-fsa.go.jp/ | Browser-validated EDINET quick search for securities, semiannual, quarterly, large-shareholding, and extraordinary reports. |
| Korea KOSPI | regional_primary | https://m.stock.naver.com/domestic/index/KOSPI/total | Mobile rendered page is easier for browser extraction than many KRX grids. |
| Korea KOSDAQ | regional_primary | https://m.stock.naver.com/domestic/index/KOSDAQ/total | Capture displayed market time. |
| Korea sectors | regional_primary | https://finance.naver.com/sise/sise_group.naver?type=upjong | Traditional provider industry tables; handle EUC-KR correctly. No same-methodology public backup is guaranteed. |
| Korea themes | regional_primary | https://finance.naver.com/sise/sise_group.naver?type=theme | Provider themes, not official industry indices. |
| Korea | official_verify | https://data.krx.co.kr/contents/MDC/MAIN/main/index.cmd | Official historical, constituent, and closing source. Form-driven grid; public mobile quotes may be delayed. |
| Korea | official_verify | https://global.krx.co.kr/main/main.jsp | Index definitions and market information, not the preferred live numeric source. |
| Korea disclosures | official_disclosure | https://englishdart.fss.or.kr/ | Browser-validated DART has Latest Disclosure, integrated search, and XBRL financial statements. English filings are voluntary translations; use the Korean original for legal-detail verification. |

## Americas, Europe, India, Australia, And Southeast Asia

| Market | Regional or sector source | Official verification / backup | Notes |
|---|---|---|---|
| United States | https://www.tradingview.com/markets/stocks-usa/sectorandindustry-sector/ | https://www.ice.com/fixed-income-data-services/index-solutions/equity-indices/products | Use ICE for index product, methodology, and licensing context; it is not a public intraday US sector-performance backup. Free feeds may not equal the official consolidated exchange feed. |
| United States visual | https://finviz.com/map.ashx?t=sec | https://finance.yahoo.com/sectors/ | Capture the page's current delay label; do not parse rectangle geometry as prices. |
| Canada | https://money.tmx.com/en/quote/%5ETSX | https://money.tmx.com/canadian-markets | The S&P/TSX Composite quote page is the current index-specific public surface; use Canadian Markets for navigation and retain the page's delay disclosure. |
| Canada disclosures | https://www.sedarplus.ca/ | issuer/regulator document link | Browser-validated SEDAR+ public issuer-document search and filing archive portal. Preserve each result's filing date and document URL. |
| United Kingdom | https://www.tradingview.com/markets/stocks-united-kingdom/sectorandindustry-sector/ | https://www.londonstockexchange.com/indices?tab=ftse-indices | The direct FTSE tab rendered index rows in the US browser. LSE public/free values may be delayed. |
| Europe | https://uk.marketscreener.com/stock-exchange/shares/europe/ | https://live.euronext.com/en/products/indices | Use the Euronext product index directory for market-specific definitions and close. |
| Germany | https://live.deutsche-boerse.com/index/dax?mic=XETR | https://www.tradingview.com/markets/stocks-germany/sectorandindustry-sector/ | Browser-validated DAX page with last, move, timestamp, and Xetra context. STOXX remains index-owner/product context, not the default numeric DAX page. |
| Switzerland | https://www.six-group.com/en/market-data/indices.html | https://www.tradingview.com/markets/stocks-switzerland/sectorandindustry-sector/ | Current SIX Indices landing page; prefer SIX for definition and closing validation. |
| India | https://www.tradingview.com/markets/stocks-india/sectorandindustry-sector/ | https://www.nseindia.com/market-data/live-market-indices | NSE is authoritative but can require a browser session and cookies. |
| India BSE verification | https://www.bseindia.com/ | https://www.nseindia.com/market-data/live-market-indices | The former `MarketWatch.aspx` entry now serves an old-bookmark migration notice, not data. Use BSE home for BSE-listed instruments and NSE for index/market-state cross-checks; do not substitute identifiers. |
| India sectors | https://www.nseindia.com/market-data/live-market-indices/heatmap | https://www.tradingview.com/markets/stocks-india/sectorandindustry-sector/ | Replaced Moneycontrol's login-gated page with NSE's browser-rendered heatmap/index surface. Treat visual coloration as visual evidence unless a numeric row is visible. |
| Australia | https://www.marketindex.com.au/asx-indices | https://www.asx.com.au/markets/trade-our-cash-market/overview/indices | Market Index is the browser-confirmed numeric public display. ASX's page is official index definition/verification and may not expose current rows in a public browser session; do not treat it as the intraday fallback unless rows render. |
| Australia sectors | https://www.marketindex.com.au/asx-sectors | https://www.tradingview.com/markets/stocks-australia/sectorandindustry-sector/ | Market Index provides GICS-oriented sector pages. |
| Singapore | https://www.sgx.com/stock-exchange/securities-prices | https://www.tradingview.com/markets/stocks-singapore/sectorandindustry-sector/ | The old SGX path redirects to this same-publisher path. The rendered table states that last-sale prices are delayed by 2 minutes; retain the delay label. |
| Thailand | https://www.set.or.th/en/market/index/set/overview | https://www.set.or.th/en/market/index/set/industry-sector-profile | Page exposes a precise Last Update; published transport delay may still be unspecified. |
| Malaysia | https://www.investing.com/indices/ftse-malaysia-klci | https://www.tradingview.com/markets/stocks-malaysia/sectorandindustry-sector/ | Browser-validated KLCI quote page shows value, move, and explicit delayed-data label. KLSE Screener remains a public local cross-check. Bursa is official verification only when it renders without Cloudflare. |
| Indonesia | https://www.investing.com/indices/idx-composite | https://www.tradingview.com/markets/stocks-indonesia/sectorandindustry-sector/ | Browser-validated JKSE page shows value, move, and explicit delayed-data label. IDX is official verification only when the browser session is not challenged; do not bypass its Cloudflare page. |
| Brazil | https://www.investing.com/indices/bovespa | https://www.tradingview.com/markets/stocks-brazil/sectorandindustry-sector/ | Browser-validated IBOV page provides the public numeric index surface. B3 remains the official source for index definition and constituents. |

Use the index owner for default US broad-index identity and official close verification:

- S&P 500: https://www.spglobal.com/spdji/en/indices/equity/sp-500/
- Nasdaq Composite: https://indexes.nasdaqomx.com/Index/Overview/COMP
- Russell US indexes: https://www.lseg.com/en/ftse-russell/indices/russell-us

Use ICE only for ICE/NYSE index products; it is not the official owner of all US broad indices.

## Futures Context

Use futures as market context, especially while cash markets are closed. Never substitute futures performance for the cash index.

- TradingView global futures quotes: https://www.tradingview.com/markets/futures/quotes-all/
- Cboe VIX futures: https://www.cboe.com/tradable-products/vix/vix-futures

The three CME URLs formerly listed here presented a browser challenge in this
US session and are not default public extraction surfaces. CME remains a
possible entitled/official reference after a permitted session is available;
do not bypass its challenge. The TradingView page is a public displayed quote
surface, not a substitute for CME's official settlement or contract metadata.

Label futures with contract code, expiry, session, and whether the change is calculated from the prior settlement.

## Macro, Rates, FX, Commodities, And Volatility

Use this section when a market snapshot needs the macro or cross-asset context
behind equity moves. These are separate from equity-index records and should
never be silently merged into an index ranking.

| Domain | Primary / official source | Public backup or discovery | Notes |
|---|---|---|---|
| United States macro and rates | https://fred.stlouisfed.org/series/DTWEXBGS | https://www.federalreserve.gov/data.htm | Browser-validated FRED series page. Use FRED `macro_series`/`policy_rate` routes; preserve the series ID, observation date, units, seasonal adjustment, and revision status. Use the Federal Reserve for release definitions. |
| Euro area rates and macro | https://data.ecb.europa.eu/ | https://ec.europa.eu/eurostat/web/main/data/database | Browser-validated ECB Data Portal plus reference-rate page. Use ECB `macro_series`, `policy_rate`, and euro `fx_reference` routes; preserve release time and revision flags. |
| Global macro | https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG | https://www.imf.org/external/datamapper/NGDP_RPCH@WEO/OEMDC/ADVEC/WEOWORLD | Browser-validated World Bank GDP-growth and IMF DataMapper pages. World Bank's public JSON endpoint returned actual observations in this verification; IMF's public DataMapper API returned 403 from this host, so use its browser-rendered table or a separately permitted endpoint. Both are low-frequency historical/forecast context, not intraday signals. Record series definition, vintage, and forecast/actual status. |
| OECD macro | https://data-explorer.oecd.org/ | https://www.oecd.org/en/data.html | Useful for harmonized inflation, labor, leading indicators, and national accounts. Record the dataset, frequency, unit, and country filter. |
| FX reference | https://data.bis.org/topics/XRU | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html | Browser-validated BIS bilateral-rate and ECB euro-reference pages. Route as `fx_reference`; preserve pair direction, reference currency, fixing date/time, and quote convention. Do not present either as executable trading quotes. |
| Policy rates | https://www.bis.org/statistics/cbpol.htm | https://fred.stlouisfed.org/ | Browser-validated BIS policy-rate and FRED pages. Route as `policy_rate`; preserve authority, rate name, effective date, rate type, and whether the series is target, corridor bound, or effective rate. |
| Energy | https://www.eia.gov/opendata/ | https://www.iea.org/data-and-statistics | EIA API/open data is US-centered; IEA provides broader energy statistics. Distinguish physical units, contract prices, and publication frequency. |
| Precious and industrial metals | https://www.lme.com/Market-Data | https://www.lbma.org.uk/prices-and-data | LME/LBMA products may be delayed or licensed. Use a public display only with the visible delay and instrument/contract captured. |
| Volatility | https://www.cboe.com/tradable-products/vix/vix-futures | https://www.cboe.com/tradable-products/vix | The VIX Futures page rendered contract rows. The VIX overview is official methodology/product discovery and may not expose a current spot value; never substitute futures for VIX spot. |
| Global risk and credit | https://fred.stlouisfed.org/series/BAMLH0A0HYM2 | https://www.newyorkfed.org/markets | Browser-confirmed FRED high-yield OAS series page with observations. For another spread, substitute an explicit FRED series URL and preserve its series ID and vintage; the former category page was discovery only. |

### Macro Source Rules

- Treat macro observations as `macro_series`, `yield`, `fx_reference`,
  `commodity`, or `volatility_index` in a downstream extension of the record
  schema; do not force them into `cash_index`.
- Prefer official machine-readable downloads or documented APIs for scheduled
  data. A revision can change an old observation, so retain `vintage_date` and
  `release_time` when available.
- Separate spot, futures, ETF proxies, and official reference rates. A proxy
  can provide context but cannot replace the underlying series.
- For rates and FX, record quote convention, tenor, local timezone, and whether
  the value is a fixing, midpoint, last trade, or settlement.

## Optional Licensed Or Keyed APIs

Keep these outside the default public-web workflow. Use them only when the user has credentials and understands plan-specific real-time entitlement, rate limits, and redistribution terms.

- Massive / Polygon: https://massive.com/docs
- Twelve Data: https://twelvedata.com/docs
- Alpha Vantage: https://www.alphavantage.co/documentation/
- Finnhub: https://finnhub.io/docs/api
- Financial Modeling Prep: https://site.financialmodelingprep.com/developer/docs
- Nasdaq Data Link: https://docs.data.nasdaq.com/docs/api-for-real-time-or-delayed-data-1

Do not describe a provider as globally real time without checking the exact exchange, instrument, subscription, and redistribution entitlement.

## Individual Securities, News, Filings, And Estimates

Read `references/information-sources.md` before using this section. These
outputs have distinct evidence requirements and must not be presented as index
records.

| Capability | Primary surfaces | Backup / scope | Notes |
|---|---|---|---|
| Global/US individual quote, K-line, valuation, ETF | https://finance.yahoo.com/quote/AAPL/ | https://www.investing.com/equities/apple-computer-inc | Browser-validated on 2026-08-13: AAPL and `0700.HK` quote pages exposed Chart, Bid, Ask, Market Cap (intraday), PE Ratio (TTM), and Price/Book (mrq). Substitute the canonical instrument URL, preserve exchange/delay text, and read `security-market-data.md` for K-line/MA and ETF rules. |
| Hong Kong individual quote, valuation, ETF | https://www.aastocks.com/en/stocks/quote/quick-quote.aspx?symbol=00700 | Yahoo Finance `0700.HK` quote page | Browser-validated on 2026-08-13: Tencent route exposed Market Cap and P/E Ratio, with an HKEX basic real-time-price statement. Treat scope and entitlement as page-specific; use `HKEX:00700` identity and preserve HKD. |
| US top-of-book / five or ten levels | https://www.cboe.com/markets/us/equities/market-statistics/book-viewer/ | entitled Nasdaq TotalView or user-configured broker feed | The free default is Cboe venue-limited real-time bids/asks; it is not a consolidated US book. Five or ten levels require an explicit authorized upgrade. |
| Hong Kong top-of-book / five or ten levels | Yahoo Finance `0700.HK`, then AASTOCKS `00700` visible Bid/Ask | entitled HKEX OMD-C or user-configured broker feed | The free default is depth=1 only and never satisfies a 5- or 10-level request. |
| China individual quote | https://quote.eastmoney.com/sz000001.html | `a-stock-data` for China-specialist requests | Tested Ping An Bank intraday page. Do not replace China-specific specialty fields with generic global pages. |
| Korea individual quote | https://m.stock.naver.com/domestic/stock/005930/total | KRX official data for history/verification | Tested Samsung Electronics page showed real-time label, price, volume, financials, and news/disclosure tabs. |
| Singapore individual quote | https://www.sgx.com/stock-exchange/securities-prices | global quote display when symbol coverage matches | SGX publicly states a two-minute last-sale delay. |
| Market and issuer news | https://finance.yahoo.com/news/ | https://www.investing.com/news/stock-market-news | Both browser-rendered timestamped headline streams on 2026-08-13. Preserve publisher/byline and published time; do not infer event causality. |
| United States filings | https://www.sec.gov/edgar/search/ | https://www.sec.gov/edgar/browse/?CIK=320193&owner=exclude | SEC EDGAR is the authoritative filing layer; route issuer-specific work by CIK or visible search result. |
| China disclosures | https://www.cninfo.com.cn/new/index | exchange/issuer document cross-check | Browser-rendered announcement table with issuer code, title, and date. |
| India disclosures | https://www.bseindia.com/corporates/ann | issuer/exchange document cross-check | Browser-rendered dated corporate-announcement results. |
| Australia disclosures | https://www.asx.com.au/markets/trade-our-cash-market/announcements | issuer document cross-check | Browser-rendered announcement table and price-sensitive flag. |
| Financial-statement convenience display | https://finance.yahoo.com/quote/AAPL/financials | SEC EDGAR / local official disclosure source | Tested AAPL income-statement table. Preserve fiscal period and currency, and verify material figures against the official filing. |
| Analyst estimates | https://finance.yahoo.com/quote/AAPL/analysis/ | named licensed API when entitled | Browser-rendered ratings/forecast page. Preserve metric period, coverage, update date, and attribution; this is not investment advice. |
| US corporate actions, event signals, and issuer materials | https://www.sec.gov/edgar/browse/?CIK=320193&owner=exclude | issuer IR document / named estimate display | Use SEC filing metadata and exhibits for dividends, buybacks, offerings, results, guidance, and issuer materials. Preserve filing date, event date, and access status separately. |
| Hong Kong corporate actions, event signals, and issuer materials | https://www1.hkexnews.hk/listedco/listconews/index/lci.html?lang=en | https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=en | Browser-validated publication stream exposes results, dividend/distribution, share-issue, inside-information and report documents. Use issuer/date/category search for focused lookup. |
| US option chain | https://finance.yahoo.com/quote/AAPL/options/ | entitled OPRA/broker feed | Browser-validated table shows Calls/Puts, strike, Bid/Ask, volume, open interest, and IV. Preserve page time/delay; it is not an entitled OPRA feed. |
| Hong Kong option chain | https://www.hkex.com.hk/eng/sorc/options/stock_options_search.aspx | entitled HKEX OMD-D or broker feed | Browser-validated free table is labelled at least 15 minutes delayed and exposes displayed Call/Put, expiry, strike, price, IV, HV, and Delta fields. Do not infer unrendered Greeks or real-time entitlement. |

HKEXnews is now a default Hong Kong filing route. The legacy title-search URL
redirects to `https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=en`, whose
browser-rendered form supports issuer, date, category, and headline filtering.
The stable default for latest publications is
`https://www1.hkexnews.hk/listedco/listconews/index/lci.html?lang=en`.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
