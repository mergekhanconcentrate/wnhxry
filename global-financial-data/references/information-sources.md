# Securities, News, Filings, And Estimates

Use this reference when the request includes an individual security, market
news, official company disclosure, financial statement, analyst estimate, or
research-like signal. Read `security-market-data.md` for K-line/OHLCV bars,
MA indicators, depth, valuation, and ETF quotes. Read
`corporate-events-and-options.md` for US/HK corporate actions, event signals,
research documents, earnings materials, and option chains. These information items are
not interchangeable with a market-index observation and must not be forced
into the numeric snapshot schema in `methodology.md`.

## Capability Boundaries

| Capability | Required evidence | Preferred source type | Never claim |
| --- | --- | --- | --- |
| `security_quote` | Symbol, exchange, visible price, displayed market time/status, and delay label | local exchange or timestamped public display | that a public page is a globally real-time consolidated feed |
| `market_news` | Headline, publisher/byline, published time, URL, and matched instruments/markets | publisher page or named aggregation page | that a headline proves the event or market causality |
| `filing_disclosure` | Issuer identity, filing/announcement type, publication time/date, official URL, and document identifier when shown | regulator, exchange, or designated disclosure system | that an aggregation page is the authoritative filing |
| `financial_statement` | Issuer identity, statement type, fiscal period/end date, currency, reported value, and source URL | official filing/disclosure; named aggregation display only as convenience data | that an aggregated row is an authoritative restatement or a like-for-like peer comparison |
| `analyst_estimate` | Issuer identity, metric/period, consensus or rating, coverage count when shown, and page update time | named estimate/ratings display | a recommendation, target price, or model estimate is a fact or investment advice |

## Browser-Validated Public Surfaces

| Scope | Capability | Source | Tested surface and use |
| --- | --- | --- | --- |
| United States | `security_quote`, `market_news`, `analyst_estimate` | Yahoo Finance | AAPL quote, news, and analysis pages rendered price, market label, headlines, and estimates/ratings tables. Coverage and real-time labels vary by exchange and symbol. |
| United States | `financial_statement` | Yahoo Finance | AAPL financials page rendered an income-statement table with period-labelled figures. Use SEC EDGAR for authoritative filing and restatement checks. |
| United States / global instruments | `security_quote`, `market_news` | Investing.com | AAPL quote and Stock Market News rendered current/after-hours fields and timestamped articles. Use the visible canonical instrument page, not an undocumented endpoint. |
| China | `security_quote` | Eastmoney | `sz000001.html` rendered Ping An Bank price, intraday time, state, volume, valuation, and related data. For China-specialist fields, delegate one aggregated request to `a-stock-data`. |
| Korea | `security_quote` | Naver Finance mobile | Samsung Electronics page rendered real-time price, market time, volume, valuation, news/disclosure tabs, and financial tabs. |
| Singapore | `security_quote` | SGX Securities Prices | Rendered listed-security rows and a two-minute price-delay statement. |
| United States | `filing_disclosure` | SEC EDGAR | Apple entity page rendered dated 10-Q, 8-K, and other official filing links. Use issuer CIK or the EDGAR search UI. |
| China | `filing_disclosure` | CNINFO | Latest-announcement table rendered issuer codes, titles, and dates. Treat CNINFO as the disclosure source, not a quote feed. |
| Hong Kong | `filing_disclosure`, `financial_statement` | HKEXnews | Latest Listed Company Information rendered release time, stock code, issuer, category, headline, document size, and document links. Use official Title Search for issuer/date/category filtering. |
| Japan | `filing_disclosure`, `financial_statement` | EDINET | Official FSA page rendered quick search for securities, semiannual, quarterly, large-shareholding, and extraordinary reports. |
| Korea | `filing_disclosure`, `financial_statement` | DART | English DART rendered Latest Disclosure, company search, and XBRL financial statements; use Korean original filings for legal-detail verification. |
| Canada | `filing_disclosure`, `financial_statement` | SEDAR+ | Official Canadian disclosure portal rendered public issuer-document search and filing/archive navigation. |
| India | `filing_disclosure` | BSE Corporate Announcements | Rendered dated announcement results and filing metadata. |
| Australia | `filing_disclosure` | ASX Announcements | Rendered publication date, price-sensitive status, issuer code/name, headline, and document size. |

## Information Item Shapes

Retain these shapes in the provider envelope or final report. Do not send them
through `validate_snapshot.py`, which validates numeric market observations.

```json
{
  "capability": "market_news",
  "headline": "Example headline",
  "publisher": "Named publisher",
  "published_at": "2026-08-13T10:00:00+08:00",
  "source_url": "https://example.com/article",
  "matched_instruments": ["NASDAQ:AAPL"],
  "summary": "Optional neutral paraphrase",
  "source_class": "public_display"
}
```

```json
{
  "capability": "filing_disclosure",
  "issuer": "Example issuer",
  "instrument_id": "NASDAQ:EXAMPLE",
  "filing_type": "10-Q",
  "published_at": "2026-08-13T10:00:00-04:00",
  "source_url": "https://example.gov/filing",
  "document_id": "optional-accession-or-announcement-id",
  "source_class": "official_disclosure"
}
```

```json
{
  "capability": "financial_statement",
  "issuer": "Example issuer",
  "instrument_id": "NASDAQ:EXAMPLE",
  "statement_type": "income_statement",
  "fiscal_period_end": "2026-06-30",
  "currency": "USD",
  "value": 0.0,
  "source_url": "https://example.com/financials",
  "source_class": "public_display",
  "verification_source_url": "https://example.gov/filing"
}
```

## Operating Rules

- Resolve a ticker with its exchange or market identifier before collecting an
  individual quote; a bare ticker is ambiguous across markets.
- Preserve `at close`, `after hours`, `overnight`, `streaming`, and delay text
  exactly as displayed. Do not treat a label on AAPL as a general entitlement
  for every instrument.
- Use official filings for financial statement figures, material events, and
  disclosure dates. An aggregated financials page is convenience data and
  needs a filing cross-check for material use.
- Keep news publication time separate from event time. Attribute claims to the
  publisher and keep an article URL.
- Treat analyst ratings, price targets, and consensus forecasts as attributed
  estimates. Report the period, currency, coverage count, and update date when
  visible; do not convert them into recommendations.
- If a disclosure page is blocked or times out, mark the official attempt and
  return a partial result rather than silently replacing it with an article.

## Verification Boundary (2026-08-13)

- A configured URL is not automatically a numeric data surface. The browser
  audit records the exact role: current display, delayed display, official
  disclosure, metadata/identity, visual-only, documentation, or blocked.
- Yahoo Finance quote, news, financials, analysis, sectors, and world-index
  pages rendered usable public values in the current US browser session.
- Investing.com Apple, world-index, KLCI, JKSE, and IBOV pages rendered usable
  values after a longer dynamic-page wait; preserve their explicit delayed or
  closed labels.
- SGX securities prices explicitly states a two-minute last-sale delay. SET
  exposes a Last Update time. Neither label should be generalized to every
  instrument on the site.
- Bursa Malaysia and the older official IDX route may show an access challenge
  depending on session. The current tested IDX Index Summary page rendered a
  numeric table; Bursa remains official verification unless its values render.
- ASX index and announcement landing pages, B3 index directory, CME equity
  index catalog, Cboe VIX landing page, FRED home, and similar pages are
  reachable reference surfaces unless a concrete series/table is opened.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
