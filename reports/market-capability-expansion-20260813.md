# Market Capability Expansion Audit

Checked: 2026-08-13

Network context: US rendered browser session

Purpose: close the identified market-coverage gaps and add clearly bounded
individual-security, news, disclosure, and estimate capabilities.

## Browser-Validated Additions

| Capability | Market/scope | URL | Observed data surface | Result |
| --- | --- | --- | --- | --- |
| `headline_index` | Germany | `https://live.deutsche-boerse.com/index/dax?mic=XETR` | DAX value, change, tables, Xetra context, and timestamp | usable public display; preserve session/time label |
| `headline_index` | Malaysia | `https://www.investing.com/indices/ftse-malaysia-klci` | KLCI value, move, range, and explicit delayed-data label | usable delayed public fallback |
| `headline_index` | Indonesia | `https://www.investing.com/indices/idx-composite` | JKSE value, move, range, and explicit delayed-data label | usable delayed public fallback |
| `headline_index` | Brazil | `https://www.investing.com/indices/bovespa` | IBOV value, move, range, and close state | usable public display; preserve close/session state |
| `security_quote` | US | `https://finance.yahoo.com/quote/AAPL/` | AAPL price, exchange, at-close/overnight labels, and time | usable instrument-specific public display |
| `security_quote` | China | `https://quote.eastmoney.com/sz000001.html` | Ping An Bank intraday price, state, time, volume, valuation | usable public display; China specialty requests remain delegated to `a-stock-data` |
| `security_quote` | Korea | `https://m.stock.naver.com/domestic/stock/005930/total` | Samsung real-time label, price, time, volume, valuation | usable public display |
| `security_quote` | Singapore | `https://www.sgx.com/stock-exchange/securities-prices` | listed-security rows and stated two-minute delay | usable delayed exchange display |
| `market_news` | Global | `https://finance.yahoo.com/news/` | timestamped named-publisher headlines | usable attributed news aggregation |
| `market_news` | Global | `https://www.investing.com/news/stock-market-news` | timestamped market-news stream | usable attributed news aggregation |
| `filing_disclosure` | US | `https://www.sec.gov/edgar/browse/?CIK=320193&owner=exclude` | dated Apple 10-Q, 8-K, 144 and document links | usable official filing source |
| `filing_disclosure` | China | `https://www.cninfo.com.cn/new/index` | issuer code, announcement title, and date rows | usable official disclosure source |
| `filing_disclosure` | India | `https://www.bseindia.com/corporates/ann` | dated corporate-announcement table | usable official disclosure source |
| `filing_disclosure` | Australia | `https://www.asx.com.au/markets/trade-our-cash-market/announcements` | issuer, date/time, price-sensitive flag, headline and document size | usable official disclosure source |
| `financial_statement` | US | `https://finance.yahoo.com/quote/AAPL/financials` | period-labelled income-statement table | usable convenience display; SEC EDGAR remains authoritative for material figures |
| `analyst_estimate` | US/global coverage | `https://finance.yahoo.com/quote/AAPL/analysis/` | analyst-ratings/estimates surface with an instrument quote context | usable public display; keep period, coverage and update metadata |

## Explicit Non-Defaults

- Bursa Malaysia and IDX official pages triggered Cloudflare verification in
  this session. They remain official verification routes only; the browser-
  validated Investing pages are the current public numeric fallbacks.
- B3's public page exposed index discovery/definition rather than a confirmed
  current index value; IBOV uses the verified Investing page while B3 remains
  official constituent/methodology context.
- HKEXnews is now browser-validated: its latest-publications page renders
  dated company announcements and documents, and the legacy title-search URL
  redirects to the current issuer/date/category search form.
- The Investing AAPL analyst-ratings URL returned a 404. Yahoo Finance is the
  validated public estimate surface for now.
- `security_quote`, `market_news`, `filing_disclosure`,
  `financial_statement`, and `analyst_estimate` are distinct routing capabilities. Only security quotes
  use the numeric snapshot schema; information items use the shapes in
  `references/information-sources.md`.

## Routing Outcome

- Germany: Deutsche Börse DAX primary, global displays as fallback.
- Malaysia: Investing KLCI primary public numeric fallback; Bursa remains
  official verification when browser access permits.
- Indonesia: Investing JKSE primary public numeric fallback; IDX remains
  official verification when browser access permits.
- Brazil: Investing IBOV primary public numeric surface; B3 remains official
  metadata/constituent source.
- News: Yahoo Finance primary and Investing.com secondary aggregation.
- Filings: SEC EDGAR (US), SEDAR+ (Canada), CNINFO (China), HKEXnews (Hong
  Kong), EDINET (Japan), DART (Korea), BSE announcements (India), and ASX
  announcements (Australia) are official disclosure routes.
