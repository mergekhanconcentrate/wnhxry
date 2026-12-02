# Securities: Bars, Indicators, Depth, Valuation, And ETFs

Use this reference for US or Hong Kong individual equities and ETFs when the
request includes K-line/OHLCV bars, MA5/MA10/MA20, a quote book, valuation, or
ETF prices. Read `information-sources.md` as well when the request also needs
news, filings, financial statements, or analyst estimates.

## Capability Contract

| Capability | Required output | Default route | Important limit |
| --- | --- | --- | --- |
| `price_bars` | Identified OHLCV bars, interval, session, timezone, adjustment, source time | timestamped chart/history display or entitled feed | A chart image or a line alone is not a bar series. |
| `technical_indicators` | Indicator name, parameters, input series, calculation convention, values and latest bar time | deterministic local derivation from validated `price_bars` | Do not report a displayed MA when only a chart is visible but its underlying values are unavailable. |
| `quote_depth` | Bid/ask price and size levels, requested/returned depth, market time, entitlement/delay label | exchange-entitled or broker feed | A best bid/ask is depth=1, never a substitute for five levels. |
| `security_valuation` | As-of time, PE basis, PB basis, market-cap value/currency, and nulls where unavailable | security quote/statistics display or entitled fundamental feed | PE can be negative, trailing, forward, or unavailable; retain the exact basis. |
| `etf_quote` | ETF identity, exchange, NAV or last price when available, price type, session and delay | exchange or instrument-specific ETF quote display | ETF is not an index and an ETF proxy must retain `proxy_for`. |

## MA5 / MA10 / MA20 Convention

Unless the requester specifies otherwise, calculate simple moving averages
from the latest **daily adjusted close** series:

`SMA(n, t) = (close_t + close_(t-1) + ... + close_(t-n+1)) / n`

Emit `indicator=SMA`, `window=5|10|20`, `interval=1d`,
`price_basis=adjusted_close`, `calculation_timezone`, `latest_bar_time`, and
whether the full window was available. If unadjusted prices are requested,
set `adjustment=none`; do not mix adjusted and unadjusted closes in one MA
series. Intraday MA must state its bar interval and session rule; it is not
comparable to a daily MA with the same window length.

## US And Hong Kong Source Policy

- The Yahoo Finance instrument pages for `AAPL` and `0700.HK` were
  browser-validated on 2026-08-13: their quote/statistics surfaces exposed a
  Chart entry, Bid, Ask, Market Cap (intraday), PE Ratio (TTM), and Price/Book
  (mrq). Use an exact instrument URL and preserve its displayed session and
  delay text. This is a `public_display`, not an entitled consolidated feed.
- The AASTOCKS `00700` quick-quote page was browser-validated on 2026-08-13:
  it exposed Market Cap and P/E Ratio and states that real-time basic Hong
  Kong market prices are supplied by HKEX. Treat that statement as page- and
  product-specific; record it in `delay_label_raw` or `entitlement_note` and
  never generalize it to every HK instrument or every field.
- **Free US book default:** Cboe Book Viewer was browser-validated on
  2026-08-13. It displays real-time current bids and asks for the Cboe U.S.
  Equities Exchanges (BZX, BYX, EDGX, and EDGA). It is venue-limited, not a
  consolidated US order book; return its venue scope and actual displayed
  levels.
- **Free HK book default:** AASTOCKS/Yahoo visible Bid/Ask may be returned as
  `levels_returned=1` when shown. It is a free top-of-book degradation, not a
  guaranteed five-level book.
- Nasdaq TotalView and HKEX OMD-C are explicit **authorized upgrades** for
  deeper/entitled books. Their official product pages were checked on
  2026-08-13. They require commercial, broker, or exchange entitlement and
  must never be tried by default or silently substituted for a free route.

## Depth Rules

For `quote_depth`, request `levels_requested` explicitly (normally 5 or 10).
Return `levels_returned` separately for bid and ask, with every level carrying
`price`, `size`, and, if visible, `order_count`. Preserve `book_scope` such as
`NASDAQ_TotalView`, `HKEX_OMD`, `exchange_top_of_book`, or
`provider_display`. Preserve whether the book is aggregated or venue-specific.

When a free source exposes only Bid/Ask:

1. return the visible top-of-book only as `levels_returned=1`, or return no
   book if neither side is visible;
2. set the provider result to `partial` or `unsupported`, never `success` for
   a five-level request;
3. state the optional authorized-upgrade route in `warnings`; and
4. do not fabricate level 2--5 prices, sizes, or order counts.

## Suggested Machine Shapes

These are capability-specific payloads, not `validate_snapshot.py` numeric
index records. Retain them inside a provider envelope or final report.

```json
{
  "capability": "price_bars",
  "instrument_id": "NASDAQ:AAPL",
  "interval": "1d",
  "adjustment": "adjusted",
  "timezone": "America/New_York",
  "bars": [{"time": "2026-08-12T16:00:00-04:00", "open": 0.0, "high": 0.0, "low": 0.0, "close": 0.0, "volume": 0}],
  "source_url": "https://example.com/chart",
  "source_class": "public_display"
}
```

```json
{
  "capability": "quote_depth",
  "instrument_id": "HKEX:00700",
  "levels_requested": 5,
  "levels_returned": {"bid": 0, "ask": 0},
  "book_scope": "HKEX_OMD",
  "entitlement_required": true,
  "status": "unsupported",
  "warnings": ["No entitled HKEX OMD or broker feed is configured."]
}
```

```json
{
  "capability": "security_valuation",
  "instrument_id": "NASDAQ:AAPL",
  "market_cap": {"value": 0.0, "currency": "USD", "basis": "intraday"},
  "pe_ratio": {"value": 0.0, "basis": "trailing_twelve_months"},
  "pb_ratio": {"value": 0.0, "basis": "most_recent_quarter"},
  "as_of": "2026-08-13T00:00:00-04:00",
  "source_url": "https://example.com/quote"
}
```

## Operating Rules

- Resolve every ticker with exchange and market before collecting data:
  `NASDAQ:AAPL`, `NYSE:SPY`, and `HKEX:00700` are unambiguous examples.
- Preserve source intervals and bar adjustments. For HK instruments, preserve
  HKD; never convert to USD merely for comparison.
- Keep ETF market price, official NAV, and underlying-index value separate.
  If an ETF is used as a sector proxy, emit `asset_type=etf_proxy` and
  `proxy_for`; it cannot replace an official sector-index record.
- K-line, quote, valuation, and depth observations may have different update
  times. Merge them only when their timestamps, session, and instrument match.
- For current or intraday requests, collect live source observations at task
  time. Historical bars and computed MAs are not evidence of a current quote.
