# US Rendered Browser Data-Surface Audit

Checked: 2026-08-12

Network context: normal US browser session

Scope: all 98 unique URLs in the source catalog before this update. This is a
rendered-browser audit, not a static HTTP probe and not a licence review.

Completion retest: all 95 unique URLs in the post-update catalog were opened
again in the same US browser session. There were 0 navigation errors and 0
actual anti-bot challenges. Three pages contained the ordinary English word
“challenge” in editorial text; they were not access controls. Dynamic pages
were waited on for 3.5 seconds in the full pass and 6 seconds in the focused
replacement pass.

## Acceptance Rule

A URL passes only for its stated role. A primary or backup quote source must
show a visible numeric table/card (or a suitable official download/API). An
index-owner, methodology, homepage, visual heatmap, or API documentation page
may pass only for its narrower verification, visual, or documentation role.

## Confirmed Numeric Surfaces

The following source families rendered the required data surface in the US
browser: Investing.com World and Major Indices; TradingView All Indices and
regional sector tables; Yahoo World Indices and Sectors; MarketScreener index
tables; all listed Eastmoney, Tonghuashun, Sina, AASTOCKS, Taiwan Index Plus,
JPX, Nikkei, Naver, HKEX, HSI, NSE, BSE home, Market Index, SGX, SET, KLSE,
IDX, Euronext, TMX, S&P DJI, Nasdaq, Cboe VIX Futures, FRED explicit-series,
ECB FX, and the listed macro-data/download portals.

The dynamic-page retest is especially important because a short initial load
can look empty. After a five-second rendered wait, all of these had visible
numbers and relevant labels:

| URL | Observed numeric evidence |
| --- | --- |
| `https://finance.yahoo.com/markets/world-indices/` | 1 table; 489 numeric tokens; world-index rows and price/change fields. |
| `https://www.investing.com/indices/major-indices` | 7 tables; 490 numeric tokens; major-index last/high/low/change/time rows. |
| `https://www.sgx.com/securities/securities-prices` | 1 table; 602 numeric tokens; securities rows and a stated two-minute price delay. |
| `https://www.set.or.th/en/market/index/set/overview` | 1 table; 215 numeric tokens; SET last, change, value, volume and last-update time. |
| `https://www.hsi.com.hk/eng/indexes/all-indexes/hsi` | 8 tables; 139 numeric tokens; index close, change and previous close. |

Visual-only sources (TradingView stock/ETF heatmaps, Eastmoney Stock Hot Map,
and Finviz Map) remain available for concentration/leadership inspection but
are not numeric quote evidence without a separately visible row/table.

## Valid Only For Narrower Roles

The following were reachable but should not be used as default intraday quote
sources unless a task opens a concrete value surface: ICE index products,
STOXX, SIX, ASX index overview, B3 index directory, LSEG Russell, Global KRX,
Federal Reserve data landing page, OECD data landing page, IEA data/statistics,
LME market-data landing page, LBMA prices landing page, New York Fed markets,
and generic FRED/World Bank/IMF/ECB/Eurostat/OECD/BIS discovery pages.

They remain useful for methodology, instrument identity, constituents, final
close/session checks, data download selection, or macro-series discovery. The
catalog and browser protocol now call these `official_metadata`,
`data_download_or_api`, `api_documentation`, or `access_gated` rather than
mislabeling them as quote tables.

The optional API URLs (Massive, Twelve Data, Alpha Vantage, Finnhub, Financial
Modeling Prep, and Nasdaq Data Link) are documentation/credential-entry
surfaces. They are not current-data observations until a permitted endpoint
call returns a validated response.

## Current-Catalog Coverage Digest

The 95 post-update URLs were classified as follows after the full pass and the
focused six-second retests:

| Effective surface | Count | Permitted use |
| --- | ---: | --- |
| `numeric_table` / `numeric_card` / confirmed download | 63 | Current index, sector, security, macro-series, or futures extraction when the page's delay/time is captured. |
| `visual_only` | 5 | Heatmap leadership/concentration only; numeric ranking requires a separate table. |
| `official_metadata` / `api_documentation` / discovery | 27 | Definitions, owners, methodology, session/close verification, dataset selection, or keyed API setup. |

No URL in the current catalog produced a browser navigation error. No actual
CAPTCHA, Cloudflare challenge, login wall, or entitlement denial was counted
as a successful numeric observation. A few pages contain the ordinary English
word “challenge” in editorial copy; the browser audit does not treat that text
as an access-control signal.

## Removed Or Replaced URLs

| Previous URL / surface | Browser result | Catalog disposition |
| --- | --- | --- |
| TWSE `/en/indices/taiex/` | Redirected to an incompatible/general surface. | Replaced with TWSE `mi-5min-indices.html`; Taiwan Index Plus remains the numeric primary. |
| LSE `/indices` base page | Needed the FTSE tab to expose current index rows. | Replaced with `/indices?tab=ftse-indices`. |
| BSE `MarketWatch.aspx` | Old-bookmark migration notice; no current market rows. | Removed; BSE home is the browser-confirmed BSE verification surface. |
| Moneycontrol sector analysis | Login/consent-gated; not a normal public extraction surface. | Replaced with NSE live-index heatmap plus the existing TradingView India sector table. |
| Bursa market-statistic page | Page missing. | Replaced with `/bm/market_information/market_data_overview`, which shows delayed FBM/Bursa values. |
| FRED credit category | Discovery/category page, not observations. | Replaced with explicit high-yield OAS series `BAMLH0A0HYM2`; other requests must likewise select an explicit series. |
| CME market-data, equity-futures, and API-information pages | Browser challenge prevented public extraction in this session. | Removed from default public routing; preserve only as entitled official references. TradingView Futures Prices is the public displayed context fallback. |

## Resulting Operating Rule

The revised catalog has 95 unique URLs. The change set replaces five legacy
entries, removes the three challenged CME defaults, and adds three
browser-validated net-new data surfaces; several replacement URLs also
consolidate formerly duplicated provider roles.
Every collection attempt must now save both `browser_status` and
`data_surface_type`; "page opened" is no longer a success condition for
extracting an index, sector, quote, or macro observation.

## Residual Limits

- A rendered value can be delayed. Preserve the page's displayed time and
  delay label; otherwise set the delay to `unknown`.
- US browser success is environment evidence, not a guarantee for another
  country, account state, or future date.
- No CAPTCHA, login, subscription, or anti-bot control was bypassed.


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
